from django.urls import path

from apps.events.views import EventCollectionView, EventSearchView

urlpatterns = [
    path("events/search", EventSearchView.as_view(), name="event-search"),
    path("events", EventCollectionView.as_view(), name="event-collection"),
]