from datetime import timedelta
from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.utils import timezone

from apps.accounts.models import User
from apps.events.models import Event


@pytest.fixture
def admin_user(db):
    return User.objects.create_superuser(
        email="admin@example.com",
        name="Event Admin",
        password="StrongPass123!",
    )


@pytest.fixture
def valid_event_data(admin_user):
    return {
        "event_code": "EVT-001",
        "name": "Python Conference",
        "description": "A developer conference",
        "venue": "Chennai Trade Centre",
        "category": "Technology",
        "start_at": timezone.now() + timedelta(days=10),
        "ticket_price": Decimal("499.00"),
        "total_seats": 100,
        "available_seats": 100,
        "created_by": admin_user,
    }


@pytest.mark.django_db
def test_event_can_be_created_with_valid_data(valid_event_data):
    event = Event(**valid_event_data)
    event.full_clean()
    event.save()

    assert event.event_code == "EVT-001"
    assert event.available_seats == 100


@pytest.mark.django_db
def test_event_code_must_be_unique(valid_event_data):
    Event.objects.create(**valid_event_data)

    duplicate = Event(**valid_event_data)

    with pytest.raises(IntegrityError):
        duplicate.save()


@pytest.mark.django_db
@pytest.mark.parametrize("price", [Decimal("0"), Decimal("-1")])
def test_ticket_price_must_be_positive(valid_event_data, price):
    event = Event(**valid_event_data)
    event.ticket_price = price

    with pytest.raises(ValidationError):
        event.full_clean()


@pytest.mark.django_db
@pytest.mark.parametrize("seats", [0, -1])
def test_total_seats_must_be_positive(valid_event_data, seats):
    event = Event(**valid_event_data)
    event.total_seats = seats

    with pytest.raises(ValidationError):
        event.full_clean()


@pytest.mark.django_db
def test_available_seats_cannot_exceed_total_seats(valid_event_data):
    event = Event(**valid_event_data)
    event.available_seats = 101

    with pytest.raises(ValidationError):
        event.full_clean()


@pytest.mark.django_db
def test_event_cannot_be_scheduled_in_the_past(valid_event_data):
    event = Event(**valid_event_data)
    event.start_at = timezone.now() - timedelta(days=1)

    with pytest.raises(ValidationError):
        event.full_clean()