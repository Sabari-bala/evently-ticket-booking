import pytest
from django.db import IntegrityError

from apps.accounts.models import User


@pytest.mark.django_db
def test_create_user_normalizes_email_and_sets_default_role():
    user = User.objects.create_user(
        email="Sabari@Example.com",
        name="Sabari",
        password="StrongPass123!",
    )

    assert user.email == "sabari@example.com"
    assert user.role == User.Role.USER
    assert user.USERNAME_FIELD == "email"


@pytest.mark.django_db
def test_user_password_is_hashed():
    raw_password = "StrongPass123!"

    user = User.objects.create_user(
        email="sabari@example.com",
        name="Sabari",
        password=raw_password,
    )

    assert user.password != raw_password
    assert user.check_password(raw_password)


@pytest.mark.django_db
def test_duplicate_email_is_rejected():
    User.objects.create_user(
        email="sabari@example.com",
        name="Sabari",
        password="StrongPass123!",
    )

    with pytest.raises(IntegrityError):
        User.objects.create_user(
            email="SABARI@example.com",
            name="Another User",
            password="AnotherPass123!",
        )


def test_user_string_representation_uses_email():
    user = User(
        email="sabari@example.com",
        name="Sabari",
    )

    assert str(user) == "sabari@example.com"
@pytest.mark.django_db
def test_database_rejects_case_insensitive_duplicate_email():
    User.objects.create_user(
        email="sabari@example.com",
        name="Sabari",
        password="StrongPass123!",
    )

    duplicate = User(
        email="SABARI@example.com",
        name="Another User",
    )
    duplicate.set_password("AnotherPass123!")

    with pytest.raises(IntegrityError):
        duplicate.save()