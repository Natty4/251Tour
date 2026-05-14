"""Transport serializers."""
from rest_framework import serializers

from .models import TransportProvider


class TransportProviderSerializer(serializers.ModelSerializer):
    """Transport provider serializer."""
    logo_url = serializers.SerializerMethodField()
    provider_type_display = serializers.CharField(source="get_provider_type_display", read_only=True)

    class Meta:
        model = TransportProvider
        fields = [
            "id", "name", "slug", "provider_type", "provider_type_display",
            "description", "city", "country", "phone", "email", "website",
            "booking_url", "price_estimate", "currency", "rating", "review_count",
            "logo_url", "is_active"
        ]

    def get_logo_url(self, obj):
        if obj.logo:
            request = self.context.get("request")
            if request:
                return request.build_absolute_uri(obj.logo.url)
            return obj.logo.url
        return None
