"""Attraction URL patterns."""
from django.urls import path

from .views import (
    AttractionListView, AttractionDetailView,
    FeaturedAttractionsView, SearchAttractionsView,
    NearbyAttractionsView,
    attraction_categories, attraction_cities
)

urlpatterns = [
    path("", AttractionListView.as_view(), name="attraction-list"),
    path("featured/", FeaturedAttractionsView.as_view(), name="attraction-featured"),
    path("search/", SearchAttractionsView.as_view(), name="attraction-search"),
    path("categories/", attraction_categories, name="attraction-categories"),
    path("cities/", attraction_cities, name="attraction-cities"),
    path("nearby/", NearbyAttractionsView.as_view(), name="attraction-nearby"),
    path("<slug:slug>/", AttractionDetailView.as_view(), name="attraction-detail"),
]
