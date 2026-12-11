from django.urls import path

from apps.events.views import EventCollectionView

urlpatterns = [
    path("events", EventCollectionView.as_view(), name="event-collection"),
]