"""AI services URL patterns."""
from django.urls import path

from .views import generate_travel_content, list_providers, attraction_recommendations

urlpatterns = [
    path("generate/", generate_travel_content, name="ai-generate"),
    path("providers/", list_providers, name="ai-providers"),
    path("recommendations/", attraction_recommendations, name="ai-recommendations"),
]
