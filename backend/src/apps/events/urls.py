from django.urls import path

from apps.events.views import (
    BookEventView,
    CancelBookingView,
    EventCollectionView,
    EventDetailView,
    AddEventSeatsView,
    EventSearchView,
    MyBookingsView,
)

urlpatterns = [
    path("events/search", EventSearchView.as_view(), name="event-search"),
    path("events/<int:event_id>/book", BookEventView.as_view(), name="event-book"),
    path("events/<int:event_id>/add-seats", AddEventSeatsView.as_view(), name="event-add-seats"),
    path("events/<int:event_id>", EventDetailView.as_view(), name="event-detail"),
    path("bookings/me", MyBookingsView.as_view(), name="my-bookings"),
    path("bookings/<int:booking_id>/cancel", CancelBookingView.as_view(), name="booking-cancel"),
    path("events", EventCollectionView.as_view(), name="event-collection"),
]