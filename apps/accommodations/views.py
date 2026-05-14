"""Accommodation views."""
from rest_framework import generics
from rest_framework.permissions import AllowAny

from .models import Accommodation
from .serializers import AccommodationSerializer


class AccommodationListView(generics.ListAPIView):
    """List accommodations."""
    queryset = Accommodation.objects.filter(is_active=True)
    serializer_class = AccommodationSerializer
    permission_classes = [AllowAny]


class AccommodationDetailView(generics.RetrieveAPIView):
    """Get accommodation detail."""
    queryset = Accommodation.objects.filter(is_active=True)
    serializer_class = AccommodationSerializer
    lookup_field = "slug"
    permission_classes = [AllowAny]
