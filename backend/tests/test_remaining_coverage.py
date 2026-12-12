from datetime import timedelta
from decimal import Decimal
from unittest.mock import patch

import pytest
from django.core.exceptions import ValidationError
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.accounts.serializers import DuplicateEmailConflict, RegisterSerializer
from apps.events.models import Event
from apps.events.services import EventNotFound


@pytest.mark.django_db
def test_register_serializer_rejects_duplicate_email():
    User.objects.create_user(
        email="existing@example.com",
        name="Existing User",
        password="TestPass123!",
    )

    serializer = RegisterSerializer(data={
        "name": "Another User",
        "email": " EXISTING@EXAMPLE.COM ",
        "password": "StrongPass123!x",
    })

    with pytest.raises(DuplicateEmailConflict):
        serializer.is_valid()


@pytest.mark.django_db
def test_create_event_view_returns_service_validation_error():
    admin = User.objects.create_user(
        email="coverage-admin@example.com",
        name="Coverage Admin",
        password="TestPass123!",
        role=User.Role.ADMIN,
    )
    client = APIClient()
    client.force_authenticate(user=admin)

    payload = {
        "event_code": "COVERAGE-CREATE-001",
        "name": "Coverage Test Event",
        "description": "Testing the API error response.",
        "venue": "Chennai",
        "category": "Technology",
        "start_at": (timezone.now() + timedelta(days=10)).isoformat(),
        "ticket_price": "100.00",
        "total_seats": 10,
        "available_seats": 10,
    }

    with patch(
        "apps.events.views.create_event",
        side_effect=ValidationError({"name": ["Service validation failed."]}),
    ):
        response = client.post("/api/events", payload, format="json")

    assert response.status_code == 400
    assert "detail" in response.data


@pytest.mark.django_db
def test_update_event_view_returns_not_found_from_service():
    admin = User.objects.create_user(
        email="update-coverage-admin@example.com",
        name="Update Coverage Admin",
        password="TestPass123!",
        role=User.Role.ADMIN,
    )
    event = Event.objects.create(
        event_code="COVERAGE-UPDATE-001",
        name="Update Coverage Event",
        description="Existing event for update coverage.",
        venue="Chennai",
        category="Technology",
        start_at=timezone.now() + timedelta(days=10),
        ticket_price=Decimal("100.00"),
        total_seats=10,
        available_seats=10,
        created_by=admin,
    )

    client = APIClient()
    client.force_authenticate(user=admin)

    payload = {
        "event_code": event.event_code,
        "name": "Updated Coverage Event",
        "description": "Updated description.",
        "venue": event.venue,
        "category": event.category,
        "start_at": (timezone.now() + timedelta(days=12)).isoformat(),
        "ticket_price": "120.00",
        "total_seats": 10,
        "available_seats": 10,
    }

    with patch(
        "apps.events.views.update_event",
        side_effect=EventNotFound,
    ):
        response = client.put(
            f"/api/events/{event.id}",
            payload,
            format="json",
        )

    assert response.status_code == 404
    assert response.data["detail"] == "Event not found."


@pytest.mark.django_db
def test_update_event_view_returns_service_validation_error():
    admin = User.objects.create_user(
        email="validation-coverage-admin@example.com",
        name="Validation Coverage Admin",
        password="TestPass123!",
        role=User.Role.ADMIN,
    )
    event = Event.objects.create(
        event_code="COVERAGE-UPDATE-002",
        name="Validation Coverage Event",
        description="Existing event for validation coverage.",
        venue="Chennai",
        category="Technology",
        start_at=timezone.now() + timedelta(days=10),
        ticket_price=Decimal("100.00"),
        total_seats=10,
        available_seats=10,
        created_by=admin,
    )

    client = APIClient()
    client.force_authenticate(user=admin)

    payload = {
        "event_code": event.event_code,
        "name": "Updated Validation Event",
        "description": "Updated description.",
        "venue": event.venue,
        "category": event.category,
        "start_at": (timezone.now() + timedelta(days=12)).isoformat(),
        "ticket_price": "120.00",
        "total_seats": 10,
        "available_seats": 10,
    }

    with patch(
        "apps.events.views.update_event",
        side_effect=ValidationError({"name": ["Service validation failed."]}),
    ):
        response = client.put(
            f"/api/events/{event.id}",
            payload,
            format="json",
        )

    assert response.status_code == 400
    assert "detail" in response.data