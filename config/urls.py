"""
URL Configuration for Tour251 API.
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from apps.core.views import health_check

from apps.admin_config.admin import admin_site

from django.urls import path, include, re_path
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi


# Schema view for Swagger
schema_view = get_schema_view(
    openapi.Info(
        title="Tour251 API",
        default_version="v1",
        description="""
        # Tour251 - Tourist Attraction API
        
        A comprehensive API for managing tourist attractions, accommodations, 
        and transport providers with AI-powered recommendations.
        
        ## Features
        - 🏛️ Tourist attractions with detailed information
        - 🏨 Accommodation listings with pricing
        - 🚇 Transport providers and routes
        - ⭐ User reviews and ratings
        - 🤖 AI-powered travel recommendations
        - 🌤️ Live weather data
        - 📍 Geolocation-based search
        
        ## Authentication
        Most endpoints are publicly readable. Write operations require authentication.
        
        ### API Key
        Include your token in the Authorization header:
        
        """,
        terms_of_service="https://www.Tour251.com/terms/",
        contact=openapi.Contact(email="api@Tour251.com"),
        license=openapi.License(name="MIT License"),
        ),
        public=True,
        permission_classes=[permissions.AllowAny],
        )


urlpatterns = [
    
    path('api/v1/', include('config.api_urls')),
    
    # Swagger Documentation
    re_path(r'^swagger(?P<format>\.json|\.yaml)$', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    path('swagger/',schema_view.with_ui('swagger', cache_timeout=0),name='schema-swagger-ui'),
    path('redoc/',schema_view.with_ui('redoc', cache_timeout=0),name='schema-redoc'),
    
    path("", health_check, name="health-check"),
    path(settings.ADMIN_URL, admin_site.urls),
    
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

    if "debug_toolbar" in settings.INSTALLED_APPS:
        import debug_toolbar
        urlpatterns = [path("__debug__/", include(debug_toolbar.urls))] + urlpatterns
