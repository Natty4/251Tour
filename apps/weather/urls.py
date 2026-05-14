"""Weather URL patterns."""
from django.urls import path

from .views import current_weather

urlpatterns = [
    path("current/", current_weather, name="current-weather"),
]
