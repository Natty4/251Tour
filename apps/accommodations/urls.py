"""Accommodation URL patterns."""
from django.urls import path

from .views import AccommodationListView, AccommodationDetailView

urlpatterns = [
    path("", AccommodationListView.as_view(), name="accommodation-list"),
    path("<slug:slug>/", AccommodationDetailView.as_view(), name="accommodation-detail"),
]
