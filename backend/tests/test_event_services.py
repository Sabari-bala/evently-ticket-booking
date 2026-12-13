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
    EventCodeConflict,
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


@pytest.mark.django_db
def test_event_available_seats_derived_from_confirmed_bookings(
    service_admin, service_user
):
    event = Event.objects.create(
        event_code="DERIVE-100",
        name="Derived Availability Event",
        description="Derived availability test",
        venue="Test Venue",
        category="Technology",
        start_at=timezone.now() + timedelta(days=10),
        ticket_price=Decimal("100.00"),
        total_seats=100,
        available_seats=100,
        created_by=service_admin,
    )

    create_booking(event_id=event.pk, user=service_user, tickets=2)

    updated = update_event(event_id=event.pk, data={"name": "Renamed"})

    assert updated.available_seats == 98


@pytest.mark.django_db
def test_update_event_increases_available_seats_when_capacity_grows(
    service_admin, service_user
):
    event = Event.objects.create(
        event_code="GROW-100",
        name="Grow Capacity Event",
        description="Capacity growth test",
        venue="Test Venue",
        category="Technology",
        start_at=timezone.now() + timedelta(days=10),
        ticket_price=Decimal("100.00"),
        total_seats=100,
        available_seats=100,
        created_by=service_admin,
    )

    create_booking(event_id=event.pk, user=service_user, tickets=2)

    updated = update_event(event_id=event.pk, data={"total_seats": 120})

    assert updated.total_seats == 120
    assert updated.available_seats == 118


@pytest.mark.django_db
def test_update_event_decreases_available_seats_when_capacity_shrinks(
    service_admin, service_user
):
    event = Event.objects.create(
        event_code="SHRINK-100",
        name="Shrink Capacity Event",
        description="Capacity shrink test",
        venue="Test Venue",
        category="Technology",
        start_at=timezone.now() + timedelta(days=10),
        ticket_price=Decimal("100.00"),
        total_seats=100,
        available_seats=100,
        created_by=service_admin,
    )

    create_booking(event_id=event.pk, user=service_user, tickets=2)

    updated = update_event(event_id=event.pk, data={"total_seats": 90})

    assert updated.total_seats == 90
    assert updated.available_seats == 88


@pytest.mark.django_db
def test_update_event_ignores_manually_supplied_available_seats(
    service_admin, service_user
):
    event = Event.objects.create(
        event_code="OVERRIDE-100",
        name="Override Attempt Event",
        description="Override attempt test",
        venue="Test Venue",
        category="Technology",
        start_at=timezone.now() + timedelta(days=10),
        ticket_price=Decimal("100.00"),
        total_seats=100,
        available_seats=100,
        created_by=service_admin,
    )

    create_booking(event_id=event.pk, user=service_user, tickets=2)

    updated = update_event(
        event_id=event.pk,
        data={"available_seats": 96},
    )

    assert updated.available_seats == 98


@pytest.mark.django_db
def test_cancelled_bookings_excluded_from_confirmed_count(
    service_admin, service_user
):
    event = Event.objects.create(
        event_code="CANCELLED-100",
        name="Cancellation Exclusion Event",
        description="Cancellation exclusion test",
        venue="Test Venue",
        category="Technology",
        start_at=timezone.now() + timedelta(days=10),
        ticket_price=Decimal("100.00"),
        total_seats=100,
        available_seats=100,
        created_by=service_admin,
    )

    booking = create_booking(
        event_id=event.pk,
        user=service_user,
        tickets=2,
    )

    cancel_booking(booking_id=booking.pk, user=service_user)

    updated = update_event(event_id=event.pk, data={"name": "Renamed"})

    assert updated.available_seats == 100


@pytest.mark.django_db
def test_add_event_seats_with_confirmed_bookings_increases_both(
    service_admin, service_user
):
    event = Event.objects.create(
        event_code="ADDSEATS-100",
        name="Add Seats Event",
        description="Add seats test",
        venue="Test Venue",
        category="Technology",
        start_at=timezone.now() + timedelta(days=10),
        ticket_price=Decimal("100.00"),
        total_seats=100,
        available_seats=100,
        created_by=service_admin,
    )

    create_booking(event_id=event.pk, user=service_user, tickets=2)

    updated = add_event_seats(event_id=event.pk, seats=10)

    assert updated.total_seats == 110
    assert updated.available_seats == 108


@pytest.mark.django_db
def test_update_event_raises_event_code_conflict_on_duplicate(
    service_admin, service_event
):
    """Service-layer race guard for duplicate event_code."""
    Event.objects.create(
        event_code="EXISTING-001",
        name="Other Event",
        description="x",
        venue="x",
        category="x",
        start_at=timezone.now() + timedelta(days=10),
        ticket_price=Decimal("100.00"),
        total_seats=10,
        available_seats=10,
        created_by=service_admin,
    )

    with pytest.raises(EventCodeConflict):
        update_event(
            event_id=service_event.pk,
            data={"event_code": "EXISTING-001"},
        )


@pytest.mark.django_db
def test_update_event_re_raises_non_duplicate_integrity_error(
    service_event, monkeypatch
):
    """Non-duplicate IntegrityErrors must propagate unchanged (services.py:194).

    The duplicate-code branch is covered by an earlier test. This test
    protects the defensive fallback: an IntegrityError unrelated to a
    duplicate event_code must reach the caller as IntegrityError, not be
    silently converted into EventCodeConflict.
    """
    from django.db import IntegrityError

    def failing_save(self, *args, **kwargs):
        raise IntegrityError("simulated non-duplicate db failure")

    monkeypatch.setattr(Event, "save", failing_save)

    with pytest.raises(IntegrityError) as exc_info:
        update_event(
            event_id=service_event.pk,
            data={"name": "Should Not Save"},
        )

    assert "simulated" in str(exc_info.value)
