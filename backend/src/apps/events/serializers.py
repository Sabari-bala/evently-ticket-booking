from rest_framework import serializers

from apps.events.models import Booking, Event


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

    def validate_event_code(self, value):
        if self.instance is not None:
            duplicate = Event.objects.filter(
                event_code=value
            ).exclude(pk=self.instance.pk).exists()

            if duplicate:
                raise serializers.ValidationError(
                    {"event_code": "This event code is already in use."}
                )

        return value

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

        if self.instance is not None:
            from django.db.models import Sum

            from apps.events.models import Booking

            confirmed_tickets = Booking.objects.filter(
                event=self.instance,
                status=Booking.Status.CONFIRMED,
            ).aggregate(total=Sum("tickets"))["total"] or 0

            effective_total = attrs.get(
                "total_seats", self.instance.total_seats
            )
            effective_available = attrs.get(
                "available_seats", self.instance.available_seats
            )

            if effective_total < confirmed_tickets:
                raise serializers.ValidationError({
                    "total_seats": "Total seats cannot be less than confirmed bookings."
                })

            if effective_available + confirmed_tickets > effective_total:
                raise serializers.ValidationError({
                    "available_seats": "Available seats plus confirmed bookings cannot exceed total seats."
                })

        return attrs


class AddSeatsRequestSerializer(serializers.Serializer):
    seats = serializers.IntegerField(min_value=1)


class EventSearchSerializer(serializers.Serializer):
    name = serializers.CharField(required=False, allow_blank=True)
    venue = serializers.CharField(required=False, allow_blank=True)
    category = serializers.CharField(required=False, allow_blank=True)
    date_from = serializers.DateField(required=False)
    date_to = serializers.DateField(required=False)
    min_price = serializers.DecimalField(
        required=False,
        max_digits=10,
        decimal_places=2,
        min_value=0,
    )
    max_price = serializers.DecimalField(
        required=False,
        max_digits=10,
        decimal_places=2,
        min_value=0,
    )

    def validate(self, attrs):
        date_from = attrs.get("date_from")
        date_to = attrs.get("date_to")
        min_price = attrs.get("min_price")
        max_price = attrs.get("max_price")

        if date_from and date_to and date_from > date_to:
            raise serializers.ValidationError({
                "date_to": "End date must be on or after the start date."
            })

        if (
            min_price is not None
            and max_price is not None
            and min_price > max_price
        ):
            raise serializers.ValidationError({
                "max_price": "Maximum price must be greater than or equal to minimum price."
            })

        return attrs


class BookingRequestSerializer(serializers.Serializer):
    tickets = serializers.IntegerField(min_value=1)


class BookingSerializer(serializers.ModelSerializer):
    event_name = serializers.CharField(source="event.name", read_only=True)
    event_code = serializers.CharField(source="event.event_code", read_only=True)
    event_start_at = serializers.DateTimeField(source="event.start_at", read_only=True)

    class Meta:
        model = Booking
        fields = [
            "id",
            "event",
            "event_name",
            "event_code",
            "event_start_at",
            "tickets",
            "total_price",
            "booked_at",
            "status",
        ]
        read_only_fields = fields