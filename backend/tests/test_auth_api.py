import pytest
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import AccessToken

from apps.accounts.models import User


@pytest.fixture
def api_client():
    return APIClient()


@pytest.mark.django_db
def test_register_creates_user_and_returns_jwt_tokens(api_client):
    response = api_client.post(
        "/api/auth/register",
        {
            "name": "Test User",
            "email": "testuser@example.com",
            "password": "StrongPassword123!",
        },
        format="json",
    )

    assert response.status_code == 201
    assert response.data["email"] == "testuser@example.com"
    assert response.data["name"] == "Test User"
    assert response.data["role"] == "USER"
    access_token = AccessToken(response.data["access"])
    assert access_token["email"] == "testuser@example.com"
    assert access_token["name"] == "Test User"
    assert "access" in response.data
    assert "refresh" in response.data
    assert User.objects.filter(email="testuser@example.com").exists()


@pytest.mark.django_db
def test_register_rejects_duplicate_email(api_client):
    User.objects.create_user(
        email="duplicate@example.com",
        name="Existing User",
        password="StrongPassword123!",
    )

    response = api_client.post(
        "/api/auth/register",
        {
            "name": "Another User",
            "email": "duplicate@example.com",
            "password": "AnotherPassword123!",
        },
        format="json",
    )

    assert response.status_code == 409
    assert User.objects.filter(email="duplicate@example.com").count() == 1


@pytest.mark.django_db
def test_login_returns_jwt_tokens_for_valid_credentials(api_client):
    User.objects.create_user(
        email="login@example.com",
        name="Login User",
        password="StrongPassword123!",
    )

    response = api_client.post(
        "/api/auth/login",
        {
            "email": "login@example.com",
            "password": "StrongPassword123!",
        },
        format="json",
    )

    assert response.status_code == 200
    access_token = AccessToken(response.data["access"])
    assert access_token["email"] == "login@example.com"
    assert access_token["name"] == "Login User"
    assert "access" in response.data
    assert "refresh" in response.data


@pytest.mark.django_db
def test_login_rejects_invalid_password(api_client):
    User.objects.create_user(
        email="invalid@example.com",
        name="Invalid User",
        password="StrongPassword123!",
    )

    response = api_client.post(
        "/api/auth/login",
        {
            "email": "invalid@example.com",
            "password": "WrongPassword123!",
        },
        format="json",
    )

    assert response.status_code == 401


@pytest.mark.django_db
def test_login_rejects_unknown_email(api_client):
    response = api_client.post(
        "/api/auth/login",
        {
            "email": "unknown@example.com",
            "password": "StrongPassword123!",
        },
        format="json",
    )

    assert response.status_code == 401

@pytest.mark.django_db
def test_register_cannot_assign_admin_role(api_client):
    response = api_client.post(
        "/api/auth/register",
        {
            "name": "Untrusted User",
            "email": "untrusted@example.com",
            "password": "StrongPassword123!",
            "role": "ADMIN",
        },
        format="json",
    )

    assert response.status_code == 201
    user = User.objects.get(email="untrusted@example.com")
    assert user.role == "USER"


@pytest.mark.django_db
def test_refresh_endpoint_returns_new_access_token(api_client):
    User.objects.create_user(
        email="refresh@example.com",
        name="Refresh User",
        password="StrongPassword123!",
    )

    login_response = api_client.post(
        "/api/auth/login",
        {
            "email": "refresh@example.com",
            "password": "StrongPassword123!",
        },
        format="json",
    )

    assert login_response.status_code == 200

    refresh_response = api_client.post(
        "/api/auth/refresh",
        {"refresh": login_response.data["refresh"]},
        format="json",
    )

    assert refresh_response.status_code == 200
    refreshed_access = AccessToken(refresh_response.data["access"])
    assert refreshed_access["email"] == "refresh@example.com"
    assert "access" in refresh_response.data