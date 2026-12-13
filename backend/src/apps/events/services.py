from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from apps.events.models import Event


class EventCodeConflict(Exception):
    """Raised when an event code is already in use."""


def create_event(*, data, created_by):
    data = dict(data)
    data["available_seats"] = data["total_seats"]
    event = Event(**data, created_by=created_by)

    try:
        with transaction.atomic():
            event.full_clean(validate_unique=False)
            event.save()
    except IntegrityError as exc:
        if Event.objects.filter(event_code=event.event_code).exists():
            raise EventCodeConflict from exc
        raise
    except ValidationError:
        raise

    return event

class EventNotFound(Exception):
    """Raised when the requested event does not exist."""


class EventNotBookable(Exception):
    """Raised when an event has already started."""


class InsufficientSeats(Exception):
    """Raised when the requested number of seats is unavailable."""


def create_booking(*, event_id, user, tickets):
    from django.db.models import F
    from django.utils import timezone

    from apps.events.models import Booking

    with transaction.atomic():
        try:
            event = Event.objects.select_for_update().get(pk=event_id)
        except Event.DoesNotExist as exc:
            raise EventNotFound from exc

        if event.start_at <= timezone.now():
            raise EventNotBookable

        updated = Event.objects.filter(
            pk=event_id,
            start_at__gt=timezone.now(),
            available_seats__gte=tickets,
        ).update(
            available_seats=F("available_seats") - tickets
        )

        if updated != 1:
            event.refresh_from_db()

            if event.start_at <= timezone.now():
                raise EventNotBookable

            raise InsufficientSeats

        total_price = event.ticket_price * tickets

        booking = Booking.objects.create(
            user=user,
            event=event,
            tickets=tickets,
            total_price=total_price,
            status=Booking.Status.CONFIRMED,
        )

        return booking


class BookingNotFound(Exception):
    """Raised when the requested booking does not exist."""


class BookingNotOwned(Exception):
    """Raised when a user attempts to cancel another user's booking."""


class BookingAlreadyCancelled(Exception):
    """Raised when a booking has already been cancelled."""


class CancellationNotAllowed(Exception):
    """Raised when an event has already started."""


def cancel_booking(*, booking_id, user):
    from django.db.models import F
    from django.utils import timezone

    from apps.events.models import Booking

    with transaction.atomic():
        try:
            booking = Booking.objects.select_for_update().get(
                pk=booking_id
            )
        except Booking.DoesNotExist as exc:
            raise BookingNotFound from exc

        if booking.user_id != user.id:
            raise BookingNotOwned

        if booking.status == Booking.Status.CANCELLED:
            raise BookingAlreadyCancelled

        event = Event.objects.select_for_update().get(
            pk=booking.event_id
        )

        if event.start_at <= timezone.now():
            raise CancellationNotAllowed

        Event.objects.filter(pk=event.pk).update(
            available_seats=F("available_seats") + booking.tickets
        )

        booking.status = Booking.Status.CANCELLED
        booking.save(update_fields=["status"])

        return booking

class EventHasBookings(Exception):
    """Raised when an event with booking history cannot be deleted."""


def update_event(*, event_id, data):
    from django.core.exceptions import ValidationError
    from django.db.models import Sum

    from apps.events.models import Booking

    try:
        with transaction.atomic():
            try:
                event = Event.objects.select_for_update().get(pk=event_id)
            except Event.DoesNotExist as exc:
                raise EventNotFound from exc

            confirmed_tickets = Booking.objects.filter(
                event=event,
                status=Booking.Status.CONFIRMED,
            ).aggregate(total=Sum("tickets"))["total"] or 0

            intended_total = data.get("total_seats", event.total_seats)

            if intended_total < confirmed_tickets:
                raise ValidationError({
                    "total_seats": (
                        "Total seats cannot be less than confirmed bookings."
                    )
                })

            correct_available = intended_total - confirmed_tickets

            if (
                "available_seats" in data
                and data["available_seats"] + confirmed_tickets > intended_total
            ):
                raise ValidationError({
                    "available_seats": (
                        "Available seats plus confirmed bookings "
                        "cannot exceed total seats."
                    )
                })

            for field, value in data.items():
                if field != "available_seats":
                    setattr(event, field, value)

            event.available_seats = correct_available

            event.full_clean(validate_unique=False)
            event.save()

            return event

    except IntegrityError as exc:
        event_code = data.get("event_code")

        if event_code and Event.objects.filter(
            event_code=event_code
        ).exclude(pk=event_id).exists():
            raise EventCodeConflict from exc

        raise


def delete_event(*, event_id):
    with transaction.atomic():
        try:
            event = Event.objects.select_for_update().get(pk=event_id)
        except Event.DoesNotExist as exc:
            raise EventNotFound from exc

        if event.bookings.exists():
            raise EventHasBookings

        event.delete()


def add_event_seats(*, event_id, seats):
    from django.db.models import F

    with transaction.atomic():
        try:
            event = Event.objects.select_for_update().get(pk=event_id)
        except Event.DoesNotExist as exc:
            raise EventNotFound from exc

        Event.objects.filter(pk=event_id).update(
            total_seats=F("total_seats") + seats,
            available_seats=F("available_seats") + seats,
        )

        event.refresh_from_db()
        return event