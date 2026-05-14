"""Transport views."""
from rest_framework import generics
from rest_framework.permissions import AllowAny

from .models import TransportProvider
from .serializers import TransportProviderSerializer


class TransportProviderListView(generics.ListAPIView):
    """List transport providers."""
    queryset = TransportProvider.objects.filter(is_active=True)
    serializer_class = TransportProviderSerializer
    filterset_fields = ["provider_type", "city"]
    permission_classes = [AllowAny]


class TransportProviderDetailView(generics.RetrieveAPIView):
    """Get transport provider detail."""
    queryset = TransportProvider.objects.filter(is_active=True)
    serializer_class = TransportProviderSerializer
    lookup_field = "slug"
    permission_classes = [AllowAny]
