from django.core.exceptions import ValidationError
from django.utils import timezone
from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.events.models import Event
from apps.events.permissions import IsAdminRole
from apps.events.serializers import EventSearchSerializer, EventSerializer
from apps.events.services import EventCodeConflict, create_event


class EventCollectionView(APIView):
    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [IsAdminRole()]

    def get(self, request):
        events = Event.objects.filter(
            start_at__gt=timezone.now()
        ).order_by("start_at")

        serializer = EventSerializer(events, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = EventSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            event = create_event(
                data=serializer.validated_data,
                created_by=request.user,
            )
        except EventCodeConflict:
            return Response(
                {"event_code": ["This event code is already in use."]},
                status=status.HTTP_409_CONFLICT,
            )
        except ValidationError as exc:
            return Response(
                {"detail": exc.message_dict if hasattr(exc, "message_dict") else exc.messages},
                status=status.HTTP_400_BAD_REQUEST,
            )

        response_serializer = EventSerializer(event)

        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED,
        )


class EventSearchView(ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = EventSerializer

    def get_queryset(self):
        search_serializer = EventSearchSerializer(
            data=self.request.query_params
        )
        search_serializer.is_valid(raise_exception=True)
        filters = search_serializer.validated_data

        queryset = Event.objects.filter(
            start_at__gt=timezone.now()
        )

        if filters.get("name"):
            queryset = queryset.filter(name__icontains=filters["name"])

        if filters.get("venue"):
            queryset = queryset.filter(venue__icontains=filters["venue"])

        if filters.get("category"):
            queryset = queryset.filter(category__icontains=filters["category"])

        if filters.get("date_from"):
            queryset = queryset.filter(
                start_at__date__gte=filters["date_from"]
            )

        if filters.get("date_to"):
            queryset = queryset.filter(
                start_at__date__lte=filters["date_to"]
            )

        if filters.get("min_price") is not None:
            queryset = queryset.filter(
                ticket_price__gte=filters["min_price"]
            )

        if filters.get("max_price") is not None:
            queryset = queryset.filter(
                ticket_price__lte=filters["max_price"]
            )

        return queryset.order_by("start_at")