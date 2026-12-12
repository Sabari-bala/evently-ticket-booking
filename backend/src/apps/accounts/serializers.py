from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework.exceptions import APIException
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from apps.accounts.models import User


class DuplicateEmailConflict(APIException):
    status_code = 409
    default_detail = "An account with this email already exists."
    default_code = "duplicate_email"


class RegisterSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(validators=[])

    password = serializers.CharField(
        write_only=True,
        validators=[validate_password],
    )

    class Meta:
        model = User
        fields = ["name", "email", "password"]

    def validate_email(self, value):
        normalized_email = value.strip().lower()

        if User.objects.filter(email__iexact=normalized_email).exists():
            raise DuplicateEmailConflict()

        return normalized_email

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["role"] = user.role
        token["name"] = user.name
        token["email"] = user.email
        return token
