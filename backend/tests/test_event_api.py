from datetime import timedelta
from decimal import Decimal

import pytest
from rest_framework.test import APIClient
from django.utils import timezone

from apps.accounts.models import User
from apps.events.models import Event


@pytest.fixture
def admin_user(db):
    return User.objects.create_superuser(
        email="admin@example.com",
        name="Admin",
        password="StrongPass123!",
    )


@pytest.fixture
def regular_user(db):
    return User.objects.create_user(
        email="user@example.com",
        name="Regular User",
        password="StrongPass123!",
    )


@pytest.fixture
def event_payload():
    return {
        "event_code": "EVT-API-001",
        "name": "Python Developer Conference",
        "description": "A technology conference",
        "venue": "Chennai Trade Centre",
        "category": "Technology",
        "start_at": (timezone.now() + timedelta(days=10)).isoformat(),
        "ticket_price": "499.00",
        "total_seats": 100,
        "available_seats": 100,
    }


@pytest.mark.django_db
def test_admin_can_create_event(admin_user, event_payload):
    client = APIClient()
    client.force_authenticate(user=admin_user)

    response = client.post(
        "/api/events",
        event_payload,
        format="json",
    )

    assert response.status_code == 201
    assert Event.objects.filter(event_code="EVT-API-001").exists()


@pytest.mark.django_db
def test_regular_user_cannot_create_event(regular_user, event_payload):
    client = APIClient()
    client.force_authenticate(user=regular_user)

    response = client.post(
        "/api/events",
        event_payload,
        format="json",
    )

    assert response.status_code == 403


@pytest.mark.django_db
def test_unauthenticated_user_cannot_create_event(event_payload):
    response = APIClient().post(
        "/api/events",
        event_payload,
        format="json",
    )

    assert response.status_code == 401


@pytest.mark.django_db
def test_duplicate_event_code_returns_conflict(admin_user, event_payload):
    client = APIClient()
    client.force_authenticate(user=admin_user)

    first_response = client.post(
        "/api/events",
        event_payload,
        format="json",
    )

    assert first_response.status_code == 201

    duplicate_response = client.post(
        "/api/events",
        event_payload,
        format="json",
    )

    assert duplicate_response.status_code == 409


@pytest.mark.django_db
def test_past_event_creation_returns_bad_request(admin_user, event_payload):
    client = APIClient()
    client.force_authenticate(user=admin_user)

    event_payload["start_at"] = (
        timezone.now() - timedelta(days=1)
    ).isoformat()

    response = client.post(
        "/api/events",
        event_payload,
        format="json",
    )

    assert response.status_code == 400
    assert not Event.objects.filter(event_code="EVT-API-001").exists()