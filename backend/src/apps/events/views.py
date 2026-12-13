from apps.events.services import EventCodeConflict
from django.core.exceptions import ValidationError
from django.utils import timezone
from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.events.models import Booking, Event
from apps.events.permissions import IsAdminRole
from apps.events.serializers import (
    BookingRequestSerializer,
    BookingSerializer,
    AddSeatsRequestSerializer,
    EventSearchSerializer,
    EventSerializer,
)
from apps.events.services import (
    EventCodeConflict,
    EventHasBookings,
    EventNotBookable,
    EventNotFound,
    InsufficientSeats,
    BookingAlreadyCancelled,
    BookingNotFound,
    BookingNotOwned,
    CancellationNotAllowed,
    add_event_seats,
    cancel_booking,
    create_booking,
    create_event,
    delete_event,
    update_event,
)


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


class BookEventView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, event_id):
        request_serializer = BookingRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)

        try:
            booking = create_booking(
                event_id=event_id,
                user=request.user,
                tickets=request_serializer.validated_data["tickets"],
            )
        except EventNotFound:
            return Response(
                {"detail": "Event not found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        except EventNotBookable:
            return Response(
                {"detail": "This event has already started."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        except InsufficientSeats:
            return Response(
                {"detail": "Not enough seats are available."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            BookingSerializer(booking).data,
            status=status.HTTP_201_CREATED,
        )


class MyBookingsView(ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = BookingSerializer

    def get_queryset(self):
        return Booking.objects.filter(
            user=self.request.user
        ).select_related("event")

class CancelBookingView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, booking_id):
        try:
            booking = cancel_booking(
                booking_id=booking_id,
                user=request.user,
            )
        except BookingNotFound:
            return Response(
                {"detail": "Booking not found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        except BookingNotOwned:
            return Response(
                {"detail": "You cannot cancel another user's booking."},
                status=status.HTTP_403_FORBIDDEN,
            )
        except BookingAlreadyCancelled:
            return Response(
                {"detail": "This booking has already been cancelled."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        except CancellationNotAllowed:
            return Response(
                {"detail": "Bookings cannot be cancelled after the event starts."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            BookingSerializer(booking).data,
            status=status.HTTP_200_OK,
        )

class EventDetailView(APIView):
    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [IsAdminRole()]

    def get(self, request, event_id):
        try:
            event = Event.objects.get(pk=event_id)
        except Event.DoesNotExist:
            return Response(
                {"detail": "Event not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(
            EventSerializer(event).data,
            status=status.HTTP_200_OK,
        )

    def put(self, request, event_id):
        try:
            event = Event.objects.get(pk=event_id)
        except Event.DoesNotExist:
            return Response(
                {"detail": "Event not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = EventSerializer(
            event,
            data=request.data,
        )
        if not serializer.is_valid():
            event_code_error = serializer.errors.get("event_code")

            if (
                isinstance(event_code_error, dict)
                and str(event_code_error.get("event_code"))
                == "This event code is already in use."
            ):
                return Response(
                    {"event_code": "This event code is already in use."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            updated_event = update_event(
                event_id=event_id,
                data=serializer.validated_data,
            )
        except EventCodeConflict:
            return Response(
                {"event_code": "This event code is already in use."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        except EventNotFound:
            return Response(
                {"detail": "Event not found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        except ValidationError as exc:
            return Response(
                {"detail": exc.message_dict if hasattr(exc, "message_dict") else exc.messages},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            EventSerializer(updated_event).data,
            status=status.HTTP_200_OK,
        )

    def delete(self, request, event_id):
        try:
            delete_event(event_id=event_id)
        except EventNotFound:
            return Response(
                {"detail": "Event not found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        except EventHasBookings:
            return Response(
                {"detail": "Events with booking history cannot be deleted."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(status=status.HTTP_204_NO_CONTENT)


class AddEventSeatsView(APIView):
    permission_classes = [IsAdminRole]

    def post(self, request, event_id):
        serializer = AddSeatsRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            event = add_event_seats(
                event_id=event_id,
                seats=serializer.validated_data["seats"],
            )
        except EventNotFound:
            return Response(
                {"detail": "Event not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(
            EventSerializer(event).data,
            status=status.HTTP_200_OK,
        )