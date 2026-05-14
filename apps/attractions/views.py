"""Attraction views."""
from django.db.models import Prefetch, Q
from django.conf import settings
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics, status
from rest_framework.decorators import api_view
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny

from .models import Attraction, City, Category
from .serializers import AttractionListSerializer, AttractionDetailSerializer
from utils.geo import get_nearby_queryset


class StandardResultsSetPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100


class AttractionListView(generics.ListAPIView):
    """List attractions with metadata.

    Query params:
    - city: Filter by city ID
    - category: Filter by category ID
    - search: Search by name/description
    - ordering: Order by rating, name, etc.
    """
    queryset = Attraction.objects.select_related("city").prefetch_related(
        "categories", "transport_providers"
    ).filter(status__in=["active", "featured"])
    serializer_class = AttractionListSerializer
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["city", "categories", "price_range", "status"]
    search_fields = ["name", "description", "short_description", "city__name"]
    ordering_fields = ["rating", "name", "created_at", "featured_order"]
    ordering = ["-is_featured", "featured_order", "-rating"]
    permission_classes = [AllowAny]


class AttractionDetailView(generics.RetrieveAPIView):
    """Get attraction detail with full info.

    Includes: coordinates, nearby attractions, accommodations,
    live weather (cached), available transport providers.
    """
    queryset = Attraction.objects.select_related("city").prefetch_related(
        "categories", "transport_providers"
    )
    serializer_class = AttractionDetailSerializer
    lookup_field = "slug"
    permission_classes = [AllowAny]


class FeaturedAttractionsView(generics.ListAPIView):
    """Get featured attractions."""
    queryset = Attraction.objects.filter(
        is_featured=True, status="featured"
    ).select_related("city").prefetch_related(
        "categories", "transport_providers"
    ).order_by("featured_order", "-rating")
    serializer_class = AttractionListSerializer
    pagination_class = StandardResultsSetPagination
    permission_classes = [AllowAny]


class SearchAttractionsView(generics.ListAPIView):
    """Search attractions across multiple fields.

    Query params:
    - q: Search query
    - lat/lon: Optional location for proximity sorting
    """
    serializer_class = AttractionListSerializer
    pagination_class = StandardResultsSetPagination
    permission_classes = [AllowAny]

    def get_queryset(self):
        query = self.request.query_params.get("q", "")
        if not query:
            return Attraction.objects.none()

        queryset = Attraction.objects.select_related("city").prefetch_related(
            "categories", "transport_providers"
        ).filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(short_description__icontains=query) |
            Q(city__name__icontains=query) |
            Q(categories__name__icontains=query) |
            Q(address__icontains=query)
        ).distinct()

        # Optional: Sort by distance if coordinates provided
        lat = self.request.query_params.get("lat")
        lon = self.request.query_params.get("lon")
        if lat and lon:
            from django.contrib.gis.geos import Point
            from django.contrib.gis.db.models.functions import Distance
            point = Point(float(lon), float(lat), srid=4326)
            queryset = queryset.annotate(
                distance=Distance("location", point)
            ).order_by("distance")

        return queryset


class NearbyAttractionsView(generics.ListAPIView):
    """
    Get nearby attractions based on latitude and longitude.

    Query params or request body:
    - lat: required
    - lng: required
    - radius: optional (default 10 km)
    """
    serializer_class = AttractionListSerializer
    pagination_class = StandardResultsSetPagination
    permission_classes = [AllowAny]

    def get_params(self):
        """
        Retrieve lat/lng/radius from query params or request body.
        Query params take priority if both are provided.
        """
        request = self.request
        lat = request.query_params.get("lat") or request.data.get("lat")
        lng = request.query_params.get("lng") or request.data.get("lng")
        radius = request.query_params.get(
            "radius", request.data.get("radius", getattr(settings, "NEARBY_ATTRACTION_DISTANCE_KM", 10.0))
        )
        return lat, lng, radius

    def get_queryset(self):
        lat, lng, radius = self.get_params()

        if lat is None or lng is None:
            return []

        try:
            lat = float(lat)
            lng = float(lng)
            radius = float(radius)
        except ValueError:
            return []

        if not (-90 <= lat <= 90) or not (-180 <= lng <= 180):
            return []

        nearby = get_nearby_queryset(
            Attraction,
            location=(lat, lng),
            distance_km=radius
        )

        # exclude distance == 0
        nearby = [a for a in nearby if hasattr(a, "distance") and a.distance.km > 0]

        return nearby

    def list(self, request, *args, **kwargs):
        """
        Override list() to inject distance_km into serializer output.
        """
        queryset = self.get_queryset()
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            data = serializer.data
            for i, attraction in enumerate(page):
                data[i]["distance_km"] = round(attraction.distance.km, 2) if hasattr(attraction, "distance") else None
            return self.get_paginated_response(data)

        serializer = self.get_serializer(queryset, many=True)
        data = serializer.data
        for i, attraction in enumerate(queryset):
            data[i]["distance_km"] = round(attraction.distance.km, 2) if hasattr(attraction, "distance") else None
        return Response(data)
    
@api_view(["GET"])
def attraction_categories(request):
    """Get all categories."""
    categories = Category.objects.all()
    return Response([
        {"id": c.id, "name": c.name, "icon": c.icon}
        for c in categories
    ])


@api_view(["GET"])
def attraction_cities(request):
    """Get all cities."""
    cities = City.objects.all()
    return Response([
        {"id": c.id, "name": c.name, "country": c.country}
        for c in cities
    ])
