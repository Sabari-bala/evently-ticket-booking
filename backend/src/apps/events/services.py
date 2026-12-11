from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from apps.events.models import Event


class EventCodeConflict(Exception):
    """Raised when an event code is already in use."""


def create_event(*, data, created_by):
    event = Event(**data, created_by=created_by)

    try:
        with transaction.atomic():
            event.full_clean(validate_unique=False)
            event.save()
    except IntegrityError as exc:
        if Event.objects.filter(event_code=event.event_code).exists():
            raise EventCodeConflict from exc
        raise
    except ValidationError:
        raise

    return event