from rest_framework import serializers

from apps.events.models import Event


class EventSerializer(serializers.ModelSerializer):
    event_code = serializers.CharField(max_length=30)

    class Meta:
        model = Event
        fields = [
            "id",
            "event_code",
            "name",
            "description",
            "venue",
            "category",
            "start_at",
            "ticket_price",
            "total_seats",
            "available_seats",
            "created_by",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "created_by",
            "created_at",
            "updated_at",
        ]

    def validate_start_at(self, value):
        from django.utils import timezone

        if value <= timezone.now():
            raise serializers.ValidationError(
                "Events must be scheduled in the future."
            )
        return value

    def validate_ticket_price(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Ticket price must be greater than zero."
            )
        return value

    def validate_total_seats(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Total seats must be greater than zero."
            )
        return value

    def validate(self, attrs):
        total_seats = attrs.get("total_seats")
        available_seats = attrs.get("available_seats")

        if (
            total_seats is not None
            and available_seats is not None
            and available_seats > total_seats
        ):
            raise serializers.ValidationError({
                "available_seats": "Available seats cannot exceed total seats."
            })

        return attrs