from datetime import timedelta
from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.accounts.models import User
from apps.events.models import Booking, Event
from apps.events.services import (
    EventNotFound,
    EventNotBookable,
    InsufficientSeats,
    BookingNotFound,
    create_event,
    create_booking,
    cancel_booking,
    update_event,
    delete_event,
    add_event_seats,
)


@pytest.fixture
def service_admin(db):
    return User.objects.create_superuser(
        email="service-admin@example.com",
        name="Service Admin",
        password="StrongPass123!",
    )


@pytest.fixture
def service_user(db):
    return User.objects.create_user(
        email="service-user@example.com",
        name="Service User",
        password="StrongPass123!",
    )


@pytest.fixture
def service_event(service_admin):
    return Event.objects.create(
        event_code="SERVICE-001",
        name="Python Service Workshop",
        description="Service test event",
        venue="Chennai Trade Centre",
        category="Technology",
        start_at=timezone.now() + timedelta(days=10),
        ticket_price=Decimal("500.00"),
        total_seats=20,
        available_seats=20,
        created_by=service_admin,
    )


@pytest.mark.django_db
def test_create_event_rejects_invalid_event_data(service_admin, service_event):
    data = {
        "event_code": "SERVICE-INVALID",
        "name": "Past Event",
        "description": "Invalid event",
        "venue": "Chennai",
        "category": "Technology",
        "start_at": timezone.now() - timedelta(days=1),
        "ticket_price": Decimal("500.00"),
        "total_seats": 10,
        "available_seats": 10,
    }

    with pytest.raises(ValidationError):
        create_event(data=data, created_by=service_admin)


@pytest.mark.django_db
def test_create_booking_rejects_missing_event(service_user):
    with pytest.raises(EventNotFound):
        create_booking(event_id=999999, user=service_user, tickets=1)


@pytest.mark.django_db
def test_create_booking_rejects_event_that_has_started(
    service_user, service_event
):
    Event.objects.filter(pk=service_event.pk).update(
        start_at=timezone.now() - timedelta(minutes=1)
    )

    with pytest.raises(EventNotBookable):
        create_booking(
            event_id=service_event.pk,
            user=service_user,
            tickets=1,
        )


@pytest.mark.django_db
def test_create_booking_rejects_insufficient_seats(
    service_user, service_event
):
    with pytest.raises(InsufficientSeats):
        create_booking(
            event_id=service_event.pk,
            user=service_user,
            tickets=21,
        )

    service_event.refresh_from_db()
    assert service_event.available_seats == 20
    assert not Booking.objects.exists()


@pytest.mark.django_db
def test_cancel_booking_rejects_missing_booking(service_user):
    with pytest.raises(BookingNotFound):
        cancel_booking(booking_id=999999, user=service_user)


@pytest.mark.django_db
def test_update_event_rejects_missing_event():
    with pytest.raises(EventNotFound):
        update_event(event_id=999999, data={"name": "Updated"})


@pytest.mark.django_db
def test_update_event_cannot_reduce_total_below_confirmed_bookings(
    service_user, service_event
):
    create_booking(
        event_id=service_event.pk,
        user=service_user,
        tickets=2,
    )

    with pytest.raises(ValidationError) as exc_info:
        update_event(
            event_id=service_event.pk,
            data={"total_seats": 1},
        )

    assert "total_seats" in exc_info.value.message_dict


@pytest.mark.django_db
def test_update_event_cannot_exceed_total_with_available_and_booked_seats(
    service_user, service_event
):
    create_booking(
        event_id=service_event.pk,
        user=service_user,
        tickets=2,
    )

    with pytest.raises(ValidationError) as exc_info:
        update_event(
            event_id=service_event.pk,
            data={
                "total_seats": 19,
                "available_seats": 18,
            },
        )

    assert "available_seats" in exc_info.value.message_dict


@pytest.mark.django_db
def test_delete_event_rejects_missing_event():
    with pytest.raises(EventNotFound):
        delete_event(event_id=999999)


@pytest.mark.django_db
def test_add_event_seats_rejects_missing_event():
    with pytest.raises(EventNotFound):
        add_event_seats(event_id=999999, seats=5)