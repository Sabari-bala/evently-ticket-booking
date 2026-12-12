from datetime import timedelta
from decimal import Decimal

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.events.models import Event


@pytest.fixture
def booking_user(db):
    return User.objects.create_user(
        email="booker@example.com",
        name="Ticket Booker",
        password="StrongPassword123!",
    )


@pytest.fixture
def another_user(db):
    return User.objects.create_user(
        email="another@example.com",
        name="Another User",
        password="StrongPassword123!",
    )


@pytest.fixture
def booking_event(admin_user):
    return Event.objects.create(
        event_code="BOOK-001",
        name="Python Summit",
        description="Python developer event",
        venue="Chennai Trade Centre",
        category="Technology",
        start_at=timezone.now() + timedelta(days=10),
        ticket_price=Decimal("500.00"),
        total_seats=20,
        available_seats=20,
        created_by=admin_user,
    )


@pytest.fixture
def admin_user(db):
    return User.objects.create_user(
        email="booking-admin@example.com",
        name="Booking Admin",
        password="StrongPassword123!",
        role="ADMIN",
    )


@pytest.mark.django_db
def test_authenticated_user_can_book_tickets(
    booking_user, booking_event
):
    client = APIClient()
    client.force_authenticate(user=booking_user)

    response = client.post(
        f"/api/events/{booking_event.id}/book",
        {"tickets": 2},
        format="json",
    )

    assert response.status_code == 201
    assert response.data["tickets"] == 2
    assert response.data["total_price"] == "1000.00"
    assert response.data["status"] == "CONFIRMED"

    booking_event.refresh_from_db()
    assert booking_event.available_seats == 18


@pytest.mark.django_db
def test_booking_requires_authentication(booking_event):
    response = APIClient().post(
        f"/api/events/{booking_event.id}/book",
        {"tickets": 1},
        format="json",
    )

    assert response.status_code == 401
    booking_event.refresh_from_db()
    assert booking_event.available_seats == 20


@pytest.mark.django_db
@pytest.mark.parametrize("tickets", [0, -1])
def test_booking_rejects_invalid_ticket_quantity(
    booking_user, booking_event, tickets
):
    client = APIClient()
    client.force_authenticate(user=booking_user)

    response = client.post(
        f"/api/events/{booking_event.id}/book",
        {"tickets": tickets},
        format="json",
    )

    assert response.status_code == 400
    booking_event.refresh_from_db()
    assert booking_event.available_seats == 20


@pytest.mark.django_db
def test_booking_rejects_quantity_above_available_seats(
    booking_user, booking_event
):
    client = APIClient()
    client.force_authenticate(user=booking_user)

    response = client.post(
        f"/api/events/{booking_event.id}/book",
        {"tickets": 21},
        format="json",
    )

    assert response.status_code == 400
    booking_event.refresh_from_db()
    assert booking_event.available_seats == 20


@pytest.mark.django_db
def test_booking_history_returns_only_current_users_bookings(
    booking_user, another_user, booking_event
):
    client = APIClient()
    client.force_authenticate(user=booking_user)

    response = client.post(
        f"/api/events/{booking_event.id}/book",
        {"tickets": 1},
        format="json",
    )
    assert response.status_code == 201

    other_client = APIClient()
    other_client.force_authenticate(user=another_user)

    other_response = other_client.get("/api/bookings/me")

    assert other_response.status_code == 200
    assert len(other_response.data) == 0

    my_response = client.get("/api/bookings/me")

    assert my_response.status_code == 200
    assert len(my_response.data) == 1
    from rest_framework.fields import DateTimeField

    assert my_response.data[0]["tickets"] == 1
    assert my_response.data[0]["event_start_at"] == DateTimeField().to_representation(
        booking_event.start_at
    )

@pytest.fixture
def confirmed_booking(booking_user, booking_event):
    from apps.events.services import create_booking

    return create_booking(
        event_id=booking_event.id,
        user=booking_user,
        tickets=2,
    )


@pytest.mark.django_db
def test_booking_owner_can_cancel_and_seats_are_restored(
    booking_user, booking_event, confirmed_booking
):
    client = APIClient()
    client.force_authenticate(user=booking_user)

    response = client.post(
        f"/api/bookings/{confirmed_booking.id}/cancel",
        format="json",
    )

    assert response.status_code == 200

    confirmed_booking.refresh_from_db()
    booking_event.refresh_from_db()

    assert confirmed_booking.status == "CANCELLED"
    assert booking_event.available_seats == 20


@pytest.mark.django_db
def test_another_user_cannot_cancel_someone_elses_booking(
    another_user, booking_event, confirmed_booking
):
    client = APIClient()
    client.force_authenticate(user=another_user)

    response = client.post(
        f"/api/bookings/{confirmed_booking.id}/cancel",
        format="json",
    )

    assert response.status_code == 403

    confirmed_booking.refresh_from_db()
    booking_event.refresh_from_db()

    assert confirmed_booking.status == "CONFIRMED"
    assert booking_event.available_seats == 18


@pytest.mark.django_db
def test_booking_cannot_be_cancelled_twice(
    booking_user, booking_event, confirmed_booking
):
    client = APIClient()
    client.force_authenticate(user=booking_user)
    url = f"/api/bookings/{confirmed_booking.id}/cancel"

    first_response = client.post(url, format="json")
    second_response = client.post(url, format="json")

    assert first_response.status_code == 200
    assert second_response.status_code == 400

    booking_event.refresh_from_db()
    assert booking_event.available_seats == 20


@pytest.mark.django_db
def test_booking_cannot_be_cancelled_after_event_starts(
    booking_user, booking_event, confirmed_booking
):
    Event.objects.filter(pk=booking_event.pk).update(
        start_at=timezone.now() - timedelta(minutes=1)
    )

    client = APIClient()
    client.force_authenticate(user=booking_user)

    response = client.post(
        f"/api/bookings/{confirmed_booking.id}/cancel",
        format="json",
    )

    assert response.status_code == 400

    confirmed_booking.refresh_from_db()
    booking_event.refresh_from_db()

    assert confirmed_booking.status == "CONFIRMED"
    assert booking_event.available_seats == 18