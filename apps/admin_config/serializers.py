"""Admin config serializers."""
from rest_framework import serializers

from .models import AdminSettings, AccessLevel


class AdminSettingsSerializer(serializers.ModelSerializer):
    """Serializer for admin settings."""

    class Meta:
        model = AdminSettings
        fields = [
            "nearby_distance_km", "nearby_max_results",
            "weather_cache_minutes", "default_ai_provider",
            "ai_max_tokens", "api_rate_limit_per_minute",
            "authenticated_rate_limit", "max_featured_attractions",
            "maintenance_mode", "site_name"
        ]
        read_only_fields = ["created_at", "updated_at"]


class AccessLevelSerializer(serializers.ModelSerializer):
    """Serializer for access levels."""
    permission_display = serializers.CharField(source="get_permission_display", read_only=True)

    class Meta:
        model = AccessLevel
        fields = [
            "id", "role", "permission", "permission_display",
            "can_manage_attractions", "can_manage_users",
            "can_manage_settings", "can_view_analytics"
        ]
