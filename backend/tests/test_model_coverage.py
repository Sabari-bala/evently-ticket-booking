import pytest

from apps.accounts.models import User
from apps.events.models import Booking, Event
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal


@pytest.mark.django_db
def test_create_user_rejects_empty_email():
    with pytest.raises(ValueError, match="email address is required"):
        User.objects.create_user(email="", name="Test User")


@pytest.mark.django_db
def test_create_superuser_rejects_is_staff_false():
    with pytest.raises(ValueError, match="is_staff=True"):
        User.objects.create_superuser(
            email="invalid-staff@example.com",
            name="Invalid Admin",
            password="TestPass123!",
            is_staff=False,
        )


@pytest.mark.django_db
def test_create_superuser_rejects_is_superuser_false():
    with pytest.raises(ValueError, match="is_superuser=True"):
        User.objects.create_superuser(
            email="invalid-superuser@example.com",
            name="Invalid Admin",
            password="TestPass123!",
            is_superuser=False,
        )


@pytest.mark.django_db
def test_event_string_representation():
    admin = User.objects.create_user(
        email="event-admin@example.com",
        name="Event Admin",
        password="TestPass123!",
        role=User.Role.ADMIN,
    )
    event = Event.objects.create(
        event_code="STRING-TEST-001",
        name="String Test Event",
        venue="Chennai",
        category="Technology",
        start_at=timezone.now() + timedelta(days=10),
        ticket_price=Decimal("100.00"),
        total_seats=10,
        available_seats=10,
        created_by=admin,
    )
    assert str(event) == "String Test Event (STRING-TEST-001)"


@pytest.mark.django_db
def test_booking_string_representation():
    user = User.objects.create_user(
        email="booking-user@example.com",
        name="Booking User",
        password="TestPass123!",
    )
    admin = User.objects.create_user(
        email="booking-admin@example.com",
        name="Booking Admin",
        password="TestPass123!",
        role=User.Role.ADMIN,
    )
    event = Event.objects.create(
        event_code="STRING-TEST-002",
        name="Booking String Test",
        venue="Chennai",
        category="Technology",
        start_at=timezone.now() + timedelta(days=10),
        ticket_price=Decimal("100.00"),
        total_seats=10,
        available_seats=8,
        created_by=admin,
    )
    booking = Booking.objects.create(
        user=user,
        event=event,
        tickets=2,
        total_price=Decimal("200.00"),
    )
    assert str(booking) == f"Booking {booking.pk} - {user.email}"