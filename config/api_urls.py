"""API v1 URL Configuration."""
from django.urls import path, include
from rest_framework.routers import DefaultRouter


router = DefaultRouter()

urlpatterns = [
    
    path("auth/", include("apps.users.urls")),
    
    # Attractions
    path('attractions/', include('apps.attractions.urls')),
    
    # Accommodations
    path('accommodations/', include('apps.accommodations.urls')),
    
    # Transport
    path('transport/', include('apps.transport.urls')),
    
    # Reviews
    path('reviews/', include('apps.reviews.urls')),
    
    # AI Services
    path('ai/', include('apps.ai_services.urls')),
    
    # Weather
    path('weather/', include('apps.weather.urls')),
    
    # Auth
    path('auth/', include('apps.users.urls')),
    
    # Admin Config (read-only)
    # path('config/', include('apps.admin_config.urls')),
    
    
]