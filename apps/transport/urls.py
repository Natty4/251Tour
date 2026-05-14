"""Transport URL patterns."""
from django.urls import path

from .views import TransportProviderListView, TransportProviderDetailView

urlpatterns = [
    path("", TransportProviderListView.as_view(), name="transport-list"),
    path("<slug:slug>/", TransportProviderDetailView.as_view(), name="transport-detail"),
]
