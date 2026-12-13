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

@pytest.fixture
def managed_event(admin_user):
    return Event.objects.create(
        event_code="MANAGE-001",
        name="Django Conference",
        description="Backend development conference",
        venue="Chennai Trade Centre",
        category="Technology",
        start_at=timezone.now() + timedelta(days=15),
        ticket_price=Decimal("750.00"),
        total_seats=100,
        available_seats=80,
        created_by=admin_user,
    )


@pytest.mark.django_db
def test_admin_can_update_event(admin_user, managed_event):
    client = APIClient()
    client.force_authenticate(user=admin_user)

    payload = {
        "event_code": managed_event.event_code,
        "name": "Advanced Django Conference",
        "description": managed_event.description,
        "venue": managed_event.venue,
        "category": managed_event.category,
        "start_at": managed_event.start_at.isoformat(),
        "ticket_price": "900.00",
        "total_seats": 100,
        "available_seats": 80,
    }

    response = client.put(
        f"/api/events/{managed_event.id}",
        payload,
        format="json",
    )

    assert response.status_code == 200

    managed_event.refresh_from_db()
    assert managed_event.name == "Advanced Django Conference"
    assert managed_event.ticket_price == Decimal("900.00")


@pytest.mark.django_db
def test_admin_cannot_update_event_with_duplicate_event_code(
    admin_user, managed_event
):
    second_event = Event.objects.create(
        event_code="SECOND-001",
        name="Second Conference",
        description="Another conference",
        venue="Chennai",
        category="Technology",
        start_at=timezone.now() + timedelta(days=20),
        ticket_price=Decimal("500.00"),
        total_seats=100,
        available_seats=100,
        created_by=admin_user,
    )

    client = APIClient()
    client.force_authenticate(user=admin_user)

    response = client.put(
        f"/api/events/{managed_event.id}",
        {
            "event_code": second_event.event_code,
            "name": managed_event.name,
            "description": managed_event.description,
            "venue": managed_event.venue,
            "category": managed_event.category,
            "start_at": managed_event.start_at.isoformat(),
            "ticket_price": str(managed_event.ticket_price),
            "total_seats": managed_event.total_seats,
            "available_seats": managed_event.available_seats,
        },
        format="json",
    )

    assert response.status_code == 400
    assert response.data == {
        "event_code": "This event code is already in use."
    }

    managed_event.refresh_from_db()
    assert managed_event.event_code == "MANAGE-001"


@pytest.mark.django_db
def test_regular_user_cannot_update_event(regular_user, managed_event):
    client = APIClient()
    client.force_authenticate(user=regular_user)

    response = client.put(
        f"/api/events/{managed_event.id}",
        {"name": "Unauthorized Update"},
        format="json",
    )

    assert response.status_code == 403

    managed_event.refresh_from_db()
    assert managed_event.name == "Django Conference"


@pytest.mark.django_db
def test_admin_can_delete_event(admin_user, managed_event):
    client = APIClient()
    client.force_authenticate(user=admin_user)

    response = client.delete(
        f"/api/events/{managed_event.id}"
    )

    assert response.status_code == 204
    assert not Event.objects.filter(pk=managed_event.id).exists()


@pytest.mark.django_db
def test_admin_can_add_seats_without_changing_existing_bookings(
    admin_user, managed_event
):
    client = APIClient()
    client.force_authenticate(user=admin_user)

    response = client.post(
        f"/api/events/{managed_event.id}/add-seats",
        {"seats": 10},
        format="json",
    )

    assert response.status_code == 200

    managed_event.refresh_from_db()
    assert managed_event.total_seats == 110
    assert managed_event.available_seats == 90


@pytest.mark.django_db
@pytest.mark.parametrize("seats", [0, -5])
def test_add_seats_rejects_non_positive_quantity(
    admin_user, managed_event, seats
):
    client = APIClient()
    client.force_authenticate(user=admin_user)

    response = client.post(
        f"/api/events/{managed_event.id}/add-seats",
        {"seats": seats},
        format="json",
    )

    assert response.status_code == 400

    managed_event.refresh_from_db()
    assert managed_event.total_seats == 100
    assert managed_event.available_seats == 80


@pytest.mark.django_db
def test_regular_user_cannot_add_seats(regular_user, managed_event):
    client = APIClient()
    client.force_authenticate(user=regular_user)

    response = client.post(
        f"/api/events/{managed_event.id}/add-seats",
        {"seats": 10},
        format="json",
    )

    assert response.status_code == 403

    managed_event.refresh_from_db()
    assert managed_event.total_seats == 100
    assert managed_event.available_seats == 80

@pytest.mark.django_db
def test_event_update_cannot_exceed_seats_remaining_after_bookings(
    admin_user, managed_event, regular_user
):
    from apps.events.services import create_booking

    booking = create_booking(
        event_id=managed_event.id,
        user=regular_user,
        tickets=2,
    )

    client = APIClient()
    client.force_authenticate(user=admin_user)

    payload = {
        "event_code": managed_event.event_code,
        "name": managed_event.name,
        "description": managed_event.description,
        "venue": managed_event.venue,
        "category": managed_event.category,
        "start_at": managed_event.start_at.isoformat(),
        "ticket_price": str(managed_event.ticket_price),
        "total_seats": 100,
        "available_seats": 99,
    }

    response = client.put(
        f"/api/events/{managed_event.id}",
        payload,
        format="json",
    )

    assert response.status_code == 400

    managed_event.refresh_from_db()
    assert managed_event.available_seats == 78


@pytest.mark.django_db
def test_event_with_booking_history_cannot_be_deleted(
    admin_user, managed_event, regular_user
):
    from apps.events.services import create_booking

    create_booking(
        event_id=managed_event.id,
        user=regular_user,
        tickets=2,
    )

    client = APIClient()
    client.force_authenticate(user=admin_user)

    response = client.delete(
        f"/api/events/{managed_event.id}"
    )

    assert response.status_code == 400
    assert Event.objects.filter(pk=managed_event.id).exists()

@pytest.mark.django_db
def test_event_detail_is_public(managed_event):
    response = APIClient().get(f"/api/events/{managed_event.id}")

    assert response.status_code == 200
    assert response.data["id"] == managed_event.id
    assert response.data["name"] == managed_event.name


@pytest.mark.django_db
def test_event_detail_returns_not_found_for_unknown_event():
    response = APIClient().get("/api/events/999999")

    assert response.status_code == 404
    assert response.data["detail"] == "Event not found."


@pytest.mark.django_db
def test_admin_update_ignores_manually_supplied_available_seats(
    admin_user, managed_event, regular_user
):
    from apps.events.services import create_booking

    create_booking(
        event_id=managed_event.id,
        user=regular_user,
        tickets=2,
    )

    client = APIClient()
    client.force_authenticate(user=admin_user)

    payload = {
        "event_code": managed_event.event_code,
        "name": managed_event.name,
        "description": managed_event.description,
        "venue": managed_event.venue,
        "category": managed_event.category,
        "start_at": managed_event.start_at.isoformat(),
        "ticket_price": str(managed_event.ticket_price),
        "total_seats": 100,
        "available_seats": 96,
    }

    response = client.put(
        f"/api/events/{managed_event.id}",
        payload,
        format="json",
    )

    assert response.status_code == 200
    assert response.data["available_seats"] == 98

    managed_event.refresh_from_db()
    assert managed_event.available_seats == 98


@pytest.mark.django_db
def test_admin_update_returns_400_on_service_event_code_conflict(
    admin_user, managed_event, monkeypatch
):
    """View maps a service-raised EventCodeConflict to a 400 response."""
    from apps.events import views as events_views
    from apps.events.services import EventCodeConflict

    def raise_conflict(*args, **kwargs):
        raise EventCodeConflict()

    monkeypatch.setattr(events_views, "update_event", raise_conflict)

    client = APIClient()
    client.force_authenticate(user=admin_user)

    payload = {
        "event_code": managed_event.event_code,
        "name": "Updated Name",
        "description": managed_event.description,
        "venue": managed_event.venue,
        "category": managed_event.category,
        "start_at": managed_event.start_at.isoformat(),
        "ticket_price": str(managed_event.ticket_price),
        "total_seats": managed_event.total_seats,
        "available_seats": managed_event.available_seats,
    }

    response = client.put(
        f"/api/events/{managed_event.id}",
        payload,
        format="json",
    )

    assert response.status_code == 400
    assert response.data == {"event_code": "This event code is already in use."}
