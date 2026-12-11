from datetime import timedelta
from decimal import Decimal

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.events.models import Event


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def admin_user(db):
    return User.objects.create_user(
        email="events-admin@example.com",
        name="Events Admin",
        password="TestPassword123!",
        role="ADMIN",
    )


@pytest.fixture
def create_event(admin_user):
    def make_event(**overrides):
        event_data = {
            "event_code": "EVT-001",
            "name": "Python Conference",
            "description": "A developer conference",
            "venue": "Chennai Trade Centre",
            "category": "Technology",
            "start_at": timezone.now() + timedelta(days=10),
            "ticket_price": Decimal("500.00"),
            "total_seats": 100,
            "available_seats": 100,
            "created_by": admin_user,
        }
        event_data.update(overrides)
        return Event.objects.create(**event_data)

    return make_event


@pytest.mark.django_db
def test_public_event_list_returns_upcoming_events_only(
    api_client, create_event
):
    upcoming = create_event(event_code="EVT-UPCOMING")
    create_event(
        event_code="EVT-PAST",
        start_at=timezone.now() - timedelta(days=1),
    )

    response = api_client.get("/api/events")

    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]["id"] == upcoming.id


@pytest.mark.django_db
def test_public_event_search_filters_by_name(api_client, create_event):
    matching = create_event(
        event_code="EVT-PYTHON",
        name="Python Developer Meetup",
    )
    create_event(
        event_code="EVT-DJANGO",
        name="Django Workshop",
    )

    response = api_client.get(
        "/api/events/search",
        {"name": "python"},
    )

    assert response.status_code == 200
    assert [item["id"] for item in response.data] == [matching.id]


@pytest.mark.django_db
def test_public_event_search_filters_by_venue_and_category(
    api_client, create_event
):
    matching = create_event(
        event_code="EVT-CHENNAI",
        venue="Chennai Convention Centre",
        category="Technology",
    )
    create_event(
        event_code="EVT-BANGALORE",
        venue="Bangalore Convention Centre",
        category="Technology",
    )

    response = api_client.get(
        "/api/events/search",
        {
            "venue": "Chennai",
            "category": "Technology",
        },
    )

    assert response.status_code == 200
    assert [item["id"] for item in response.data] == [matching.id]


@pytest.mark.django_db
def test_public_event_search_filters_by_date_range(
    api_client, create_event
):
    matching = create_event(
        event_code="EVT-DATE-MATCH",
        start_at=timezone.now() + timedelta(days=5),
    )
    create_event(
        event_code="EVT-DATE-OUTSIDE",
        start_at=timezone.now() + timedelta(days=20),
    )

    response = api_client.get(
        "/api/events/search",
        {
            "date_from": (timezone.now() + timedelta(days=3)).date().isoformat(),
            "date_to": (timezone.now() + timedelta(days=10)).date().isoformat(),
        },
    )

    assert response.status_code == 200
    assert [item["id"] for item in response.data] == [matching.id]


@pytest.mark.django_db
def test_public_event_search_filters_by_price_range(
    api_client, create_event
):
    matching = create_event(
        event_code="EVT-PRICE-MATCH",
        ticket_price=Decimal("500.00"),
    )
    create_event(
        event_code="EVT-PRICE-OUTSIDE",
        ticket_price=Decimal("1500.00"),
    )

    response = api_client.get(
        "/api/events/search",
        {
            "min_price": "400",
            "max_price": "600",
        },
    )

    assert response.status_code == 200
    assert [item["id"] for item in response.data] == [matching.id]
