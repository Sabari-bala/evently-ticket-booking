from datetime import timedelta
from decimal import Decimal

import pytest
from django.db import IntegrityError
from django.utils import timezone

from apps.accounts.models import User
from apps.events.models import Event
from apps.events.services import EventNotBookable, create_booking, create_event


@pytest.mark.django_db
def test_create_event_reraises_unrelated_integrity_error(monkeypatch):
    admin = User.objects.create_user(
        email="integrity-admin@example.com",
        name="Integrity Admin",
        password="TestPass123!",
        role=User.Role.ADMIN,
    )

    def raise_integrity_error(self, *args, **kwargs):
        raise IntegrityError("Unrelated database constraint failure")

    monkeypatch.setattr(Event, "save", raise_integrity_error)

    data = {
        "event_code": "INTEGRITY-TEST-001",
        "name": "Integrity Test Event",
        "description": "Integrity test description",
        "venue": "Chennai",
        "category": "Technology",
        "start_at": timezone.now() + timedelta(days=10),
        "ticket_price": Decimal("100.00"),
        "total_seats": 10,
        "available_seats": 10,
    }

    with pytest.raises(IntegrityError, match="Unrelated database"):
        create_event(data=data, created_by=admin)


@pytest.mark.django_db
def test_booking_rejects_event_that_starts_during_seat_update(monkeypatch):
    user = User.objects.create_user(
        email="race-user@example.com",
        name="Race User",
        password="TestPass123!",
    )
    before_start = timezone.now()
    event_start = before_start + timedelta(seconds=10)
    after_start = event_start + timedelta(seconds=10)

    event = Event.objects.create(
        event_code="RACE-TEST-001",
        name="Race Condition Test",
        venue="Chennai",
        category="Technology",
        start_at=event_start,
        ticket_price=Decimal("100.00"),
        total_seats=10,
        available_seats=10,
        created_by=User.objects.create_user(
            email="race-admin@example.com",
            name="Race Admin",
            password="TestPass123!",
            role=User.Role.ADMIN,
        ),
    )

    times = iter([before_start, after_start, after_start])
    monkeypatch.setattr(timezone, "now", lambda: next(times))

    with pytest.raises(EventNotBookable):
        create_booking(event_id=event.id, user=user, tickets=1)

    event.refresh_from_db()
    assert event.available_seats == 10