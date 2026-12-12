"""Create local Evently demo accounts and sample data.

Run from backend/src with:
    python seed_dev.py

This script is for local development only. It does not delete or reset data.
"""

from datetime import timedelta
from decimal import Decimal


ADMIN_EMAIL = "admin@evently.local"
ADMIN_PASSWORD = "Evently@2026#Admin"
CUSTOMER_EMAIL = "customer@evently.local"
CUSTOMER_PASSWORD = "Evently@2026#User"


def seed_demo_data():
    """Create the local demo users and one sample event idempotently."""
    from django.utils import timezone

    from apps.accounts.models import User
    from apps.events.models import Event

    admin, admin_created = User.objects.get_or_create(
        email=ADMIN_EMAIL,
        defaults={
            "name": "Evently Admin",
            "role": User.Role.ADMIN,
            "is_staff": True,
            "is_superuser": True,
            "is_active": True,
        },
    )
    if admin_created:
        admin.set_password(ADMIN_PASSWORD)
        admin.save(update_fields=["password"])
    else:
        admin_fields = []
        if admin.role != User.Role.ADMIN:
            admin.role = User.Role.ADMIN
            admin_fields.append("role")
        if not admin.is_staff:
            admin.is_staff = True
            admin_fields.append("is_staff")
        if not admin.is_superuser:
            admin.is_superuser = True
            admin_fields.append("is_superuser")
        if not admin.is_active:
            admin.is_active = True
            admin_fields.append("is_active")
        if admin_fields:
            admin.save(update_fields=admin_fields)

    customer, customer_created = User.objects.get_or_create(
        email=CUSTOMER_EMAIL,
        defaults={
            "name": "Evently Customer",
            "role": User.Role.USER,
            "is_active": True,
        },
    )
    if customer_created:
        customer.set_password(CUSTOMER_PASSWORD)
        customer.save(update_fields=["password"])

    event, _ = Event.objects.get_or_create(
        event_code="EVT-LOCAL-001",
        defaults={
            "name": "Evently Developer Meetup",
            "description": "A sample event for local booking demonstrations.",
            "venue": "Chennai Trade Centre",
            "category": "Technology",
            "start_at": timezone.now() + timedelta(days=14),
            "ticket_price": Decimal("499.00"),
            "total_seats": 100,
            "available_seats": 100,
            "created_by": admin,
        },
    )

    return {"admin": admin, "customer": customer, "event": event}


def main():
    import os

    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

    import django

    django.setup()
    seed_demo_data()
    print("Evently local demo data is ready.")
    print(f"Admin: {ADMIN_EMAIL}")
    print(f"Customer: {CUSTOMER_EMAIL}")
    print("Existing passwords and bookings are not reset.")


if __name__ == "__main__":
    main()
