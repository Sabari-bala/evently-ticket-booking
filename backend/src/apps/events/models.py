from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from django.utils import timezone


class Event(models.Model):
    event_code = models.CharField(max_length=30, unique=True)
    name = models.CharField(max_length=200)
    description = models.TextField()
    venue = models.CharField(max_length=255)
    category = models.CharField(max_length=100)
    start_at = models.DateTimeField()
    ticket_price = models.DecimalField(max_digits=10, decimal_places=2)
    total_seats = models.PositiveIntegerField()
    available_seats = models.PositiveIntegerField()
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_events",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["start_at"]
        constraints = [
            models.CheckConstraint(
                condition=Q(ticket_price__gt=0),
                name="event_ticket_price_positive",
            ),
            models.CheckConstraint(
                condition=Q(total_seats__gt=0),
                name="event_total_seats_positive",
            ),
            models.CheckConstraint(
                condition=Q(available_seats__lte=models.F("total_seats")),
                name="event_available_seats_lte_total",
            ),
        ]

    def clean(self):
        super().clean()
        errors = {}

        if self.start_at and self.start_at <= timezone.now():
            errors["start_at"] = "Events must be scheduled in the future."

        if self.ticket_price is not None and self.ticket_price <= 0:
            errors["ticket_price"] = "Ticket price must be greater than zero."

        if self.total_seats is not None and self.total_seats <= 0:
            errors["total_seats"] = "Total seats must be greater than zero."

        if (
            self.available_seats is not None
            and self.total_seats is not None
            and self.available_seats > self.total_seats
        ):
            errors["available_seats"] = (
                "Available seats cannot exceed total seats."
            )

        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return f"{self.name} ({self.event_code})"