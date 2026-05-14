"""Accommodation serializers."""
from rest_framework import serializers

from .models import Accommodation


class AccommodationSerializer(serializers.ModelSerializer):
    """Accommodation serializer."""
    image_url = serializers.SerializerMethodField()
    distance_km = serializers.SerializerMethodField()

    class Meta:
        model = Accommodation
        fields = [
            "id", "name", "slug", "accommodation_type", "description",
            "city", "country", "image_url", "rating", "price_per_night",
            "currency", "amenities", "phone", "email", "website", "booking_url",
            "distance_km", "latitude", "longitude", "is_active"
        ]

    def get_image_url(self, obj):
        if obj.image:
            request = self.context.get("request")
            if request:
                return request.build_absolute_uri(obj.image.url)
            return obj.image.url
        return None

    def get_distance_km(self, obj):
        if hasattr(obj, "distance"):
            return round(obj.distance.km, 2)
        return None
