import pytest

from apps.accounts.models import User
from apps.events.models import Event
from seed_dev import (
    ADMIN_EMAIL,
    ADMIN_PASSWORD,
    CUSTOMER_EMAIL,
    CUSTOMER_PASSWORD,
    seed_demo_data,
)


@pytest.mark.django_db
def test_seed_demo_data_creates_local_accounts_and_sample_event():
    seeded = seed_demo_data()

    admin = User.objects.get(email=ADMIN_EMAIL)
    customer = User.objects.get(email=CUSTOMER_EMAIL)

    assert admin.role == User.Role.ADMIN
    assert admin.is_staff is True
    assert admin.is_superuser is True
    assert admin.check_password(ADMIN_PASSWORD)

    assert customer.role == User.Role.USER
    assert customer.check_password(CUSTOMER_PASSWORD)

    assert seeded["event"].event_code == "EVT-LOCAL-001"
    assert seeded["event"].created_by == admin


@pytest.mark.django_db
def test_seed_demo_data_is_idempotent_and_preserves_existing_passwords():
    seed_demo_data()
    customer = User.objects.get(email=CUSTOMER_EMAIL)
    customer.set_password("A separately changed password 123!")
    customer.save(update_fields=["password"])

    seed_demo_data()

    assert User.objects.filter(email=ADMIN_EMAIL).count() == 1
    assert User.objects.filter(email=CUSTOMER_EMAIL).count() == 1
    assert Event.objects.filter(event_code="EVT-LOCAL-001").count() == 1

    customer.refresh_from_db()
    assert customer.check_password("A separately changed password 123!")
