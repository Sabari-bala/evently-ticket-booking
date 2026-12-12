from datetime import timedelta
from decimal import Decimal

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.events.models import Event
from apps.events.services import create_booking


@pytest.fixture
def edge_admin(db):
    return User.objects.create_superuser(
        email="edge-admin@example.com",
        name="Edge Admin",
        password="StrongPass123!",
    )


@pytest.fixture
def edge_user(db):
    return User.objects.create_user(
        email="edge-user@example.com",
        name="Edge User",
        password="StrongPass123!",
    )


@pytest.fixture
def edge_event(edge_admin):
    return Event.objects.create(
        event_code="EDGE-001",
        name="Edge Case Workshop",
        description="API edge case tests",
        venue="Chennai Trade Centre",
        category="Technology",
        start_at=timezone.now() + timedelta(days=10),
        ticket_price=Decimal("500.00"),
        total_seats=20,
        available_seats=20,
        created_by=edge_admin,
    )


def event_update_payload(event):
    return {
        "event_code": event.event_code,
        "name": event.name,
        "description": event.description,
        "venue": event.venue,
        "category": event.category,
        "start_at": event.start_at.isoformat(),
        "ticket_price": str(event.ticket_price),
        "total_seats": event.total_seats,
        "available_seats": event.available_seats,
    }


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("ticket_price", "0.00"),
        ("total_seats", 0),
    ],
)
def test_event_creation_rejects_non_positive_values(edge_admin, field, value):
    client = APIClient()
    client.force_authenticate(user=edge_admin)

    payload = {
        "event_code": f"EDGE-INVALID-{field}",
        "name": "Invalid Event",
        "description": "Invalid payload",
        "venue": "Chennai",
        "category": "Technology",
        "start_at": (timezone.now() + timedelta(days=10)).isoformat(),
        "ticket_price": "500.00",
        "total_seats": 10,
        "available_seats": 10,
    }
    payload[field] = value

    response = client.post("/api/events", payload, format="json")

    assert response.status_code == 400
    assert field in response.data


@pytest.mark.django_db
def test_event_creation_rejects_available_seats_above_total(edge_admin):
    client = APIClient()
    client.force_authenticate(user=edge_admin)

    payload = {
        "event_code": "EDGE-SEATS-INVALID",
        "name": "Invalid Seat Event",
        "description": "Invalid seat count",
        "venue": "Chennai",
        "category": "Technology",
        "start_at": (timezone.now() + timedelta(days=10)).isoformat(),
        "ticket_price": "500.00",
        "total_seats": 10,
        "available_seats": 11,
    }

    response = client.post("/api/events", payload, format="json")

    assert response.status_code == 400
    assert "available_seats" in response.data


@pytest.mark.django_db
def test_booking_returns_not_found_for_missing_event(edge_user):
    client = APIClient()
    client.force_authenticate(user=edge_user)

    response = client.post("/api/events/999999/book", {"tickets": 1}, format="json")

    assert response.status_code == 404


@pytest.mark.django_db
def test_booking_rejects_event_that_has_started(edge_user, edge_event):
    Event.objects.filter(pk=edge_event.pk).update(
        start_at=timezone.now() - timedelta(minutes=1)
    )

    client = APIClient()
    client.force_authenticate(user=edge_user)

    response = client.post(
        f"/api/events/{edge_event.pk}/book",
        {"tickets": 1},
        format="json",
    )

    assert response.status_code == 400
    assert "already started" in response.data["detail"]


@pytest.mark.django_db
def test_cancel_booking_returns_not_found(edge_user):
    client = APIClient()
    client.force_authenticate(user=edge_user)

    response = client.post("/api/bookings/999999/cancel", format="json")

    assert response.status_code == 404


@pytest.mark.django_db
def test_admin_update_returns_not_found_for_missing_event(edge_admin):
    client = APIClient()
    client.force_authenticate(user=edge_admin)

    payload = {
        "event_code": "EDGE-MISSING",
        "name": "Missing Event",
        "description": "Not persisted",
        "venue": "Chennai",
        "category": "Technology",
        "start_at": (timezone.now() + timedelta(days=10)).isoformat(),
        "ticket_price": "500.00",
        "total_seats": 10,
        "available_seats": 10,
    }

    response = client.put("/api/events/999999", payload, format="json")

    assert response.status_code == 404


@pytest.mark.django_db
def test_admin_delete_returns_not_found_for_missing_event(edge_admin):
    client = APIClient()
    client.force_authenticate(user=edge_admin)

    response = client.delete("/api/events/999999")

    assert response.status_code == 404


@pytest.mark.django_db
def test_admin_add_seats_returns_not_found_for_missing_event(edge_admin):
    client = APIClient()
    client.force_authenticate(user=edge_admin)

    response = client.post(
        "/api/events/999999/add-seats",
        {"seats": 5},
        format="json",
    )

    assert response.status_code == 404


@pytest.mark.django_db
def test_search_rejects_reversed_date_range():
    response = APIClient().get(
        "/api/events/search",
        {
            "date_from": (timezone.now() + timedelta(days=10)).date().isoformat(),
            "date_to": (timezone.now() + timedelta(days=5)).date().isoformat(),
        },
    )

    assert response.status_code == 400
    assert "date_to" in response.data


@pytest.mark.django_db
def test_search_rejects_reversed_price_range():
    response = APIClient().get(
        "/api/events/search",
        {"min_price": "900.00", "max_price": "100.00"},
    )

    assert response.status_code == 400
    assert "max_price" in response.data


@pytest.mark.django_db
def test_event_update_rejects_total_seats_below_confirmed_bookings(
    edge_admin, edge_user, edge_event
):
    create_booking(
        event_id=edge_event.pk,
        user=edge_user,
        tickets=2,
    )

    client = APIClient()
    client.force_authenticate(user=edge_admin)

    payload = event_update_payload(edge_event)
    payload["total_seats"] = 1
    payload["available_seats"] = 1

    response = client.put(
        f"/api/events/{edge_event.pk}",
        payload,
        format="json",
    )

    assert response.status_code == 400
    assert "total_seats" in response.data