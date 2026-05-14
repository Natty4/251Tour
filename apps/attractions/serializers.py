"""Attraction serializers."""
from django.conf import  settings
from rest_framework import serializers

from .models import (
    Attraction, City, Category,
    SafetyAndHealth, CultureAndEtiquette,
    HealthGuide, EntryRequirement
)


class SafetyAndHealthSerializer(serializers.ModelSerializer):
    """Safety and health information serializer."""
    
    class Meta:
        model = SafetyAndHealth
        fields = [
            "id", "safety_rating", "safety_description",
            "emergency_contacts", "nearest_hospital", "nearest_police",
            "vaccination_required", "health_advisory",
            "altitude_meters", "air_quality_index",
            "wheelchair_accessible", "accessibility_features",
            "covid_guidelines", "mask_required",
            "social_distancing", "capacity_limit"
        ]


class CultureAndEtiquetteSerializer(serializers.ModelSerializer):
    """Culture and etiquette serializer."""
    
    class Meta:
        model = CultureAndEtiquette
        fields = [
            "id", "cultural_significance", "historical_background",
            "local_customs", "dress_code", "dress_code_strictness",
            "photography_allowed", "photography_restrictions",
            "flash_photography", "tripod_allowed",
            "tipping_custom", "greeting_custom", "language_tips",
            "religious_sensitivity", "sacred_sites_info",
            "dining_etiquette", "bargaining_accepted",
            "bargaining_tips"
        ]


class HealthGuideSerializer(serializers.ModelSerializer):
    """Health guide serializer."""
    
    class Meta:
        model = HealthGuide
        fields = [
            "id", "nearest_hospital", "hospital_distance_km",
            "nearest_pharmacy", "pharmacy_distance_km",
            "altitude_sickness_risk", "altitude_warning",
            "mosquito_borne_diseases", "mosquito_prevention",
            "tap_water_safe", "water_advisory",
            "food_safety_tips",
            "travel_insurance_recommended", "insurance_tips",
            "emergency_phrases",
            "sun_protection_needed", "heat_stroke_risk",
            "cold_exposure_risk"
        ]


class EntryRequirementSerializer(serializers.ModelSerializer):
    """Entry requirements serializer."""
    
    class Meta:
        model = EntryRequirement
        fields = [
            "id", "has_entry_fee",
            "adult_price", "child_price", "senior_price",
            "student_price", "family_price", "currency",
            "free_admission_days",
            "advance_booking_required", "booking_url",
            "ticket_validity",
            "passport_required", "id_required", "visa_required",
            "minimum_age", "maximum_age", "children_allowed",
            "group_discounts", "max_group_size",
            "guided_tour_available",
            "disability_discount", "companion_free"
        ]


class AttractionListSerializer(serializers.ModelSerializer):
    """Serializer for attraction list view."""
    city = serializers.StringRelatedField()
    categories = serializers.StringRelatedField(many=True)
    available_transport = serializers.SerializerMethodField()
    hero_image_url = serializers.SerializerMethodField()
    review_summary = serializers.SerializerMethodField()
    coordinates = serializers.SerializerMethodField()

    class Meta:
        model = Attraction
        fields = [
            "id", "name", "slug", "short_description",
            "city", "categories", "hero_image_url",
            "rating", "review_count", "price_range",
            "duration_minutes", "is_featured",
            "available_transport", "coordinates",
            "review_summary", "status"
        ]

    def get_hero_image_url(self, obj):
        if obj.hero_image:
            request = self.context.get("request")
            if request:
                return request.build_absolute_uri(obj.hero_image.url)
            return obj.hero_image.url
        return None

    def get_available_transport(self, obj):
        providers = obj.transport_providers.filter(is_active=True)
        return [
            {
                "id": p.id,
                "name": p.name,
                "type": p.provider_type,
                "price_estimate": p.price_estimate
            }
            for p in providers[:3]
        ]
    
    def get_review_summary(self, obj):
        return {
            "rating": float(obj.rating),
            "count": obj.review_count
        }
    
    def get_coordinates(self, obj):
        if obj.latitude and obj.longitude:
            return {
                "latitude": obj.latitude,
                "longitude": obj.longitude
            }
        return None


class AttractionDetailSerializer(serializers.ModelSerializer):
    """Complete attraction detail serializer with all travel information."""
    city = serializers.StringRelatedField()
    categories = serializers.StringRelatedField(many=True)
    
    # Travel information
    safety_health = SafetyAndHealthSerializer(read_only=True)
    culture_etiquette = CultureAndEtiquetteSerializer(read_only=True)
    health_guide = HealthGuideSerializer(read_only=True)
    entry_requirements = EntryRequirementSerializer(read_only=True)
    
    # Dynamic data
    nearby_attractions = serializers.SerializerMethodField()
    nearby_accommodations = serializers.SerializerMethodField()
    weather = serializers.SerializerMethodField()
    available_transport = serializers.SerializerMethodField()
    reviews = serializers.SerializerMethodField()
    
    # Media
    hero_image_url = serializers.SerializerMethodField()
    gallery_urls = serializers.SerializerMethodField()
    coordinates = serializers.SerializerMethodField()

    class Meta:
        model = Attraction
        fields = [
            "id", "name", "slug", "description", "short_description",
            "city", "categories", "coordinates", "address",
            "hero_image_url", "gallery_urls", "video_url",
            "rating", "review_count", "price_range",
            "opening_hours", "duration_minutes",
            "best_time_to_visit", "peak_hours",
            "status", "is_featured",
            "safety_health", "culture_etiquette",
            "health_guide", "entry_requirements",
            "nearby_attractions", "nearby_accommodations",
            "weather", "available_transport", "reviews",
            "created_at", "updated_at"
        ]

    def get_hero_image_url(self, obj):
        if obj.hero_image:
            request = self.context.get("request")
            if request:
                return request.build_absolute_uri(obj.hero_image.url)
            return obj.hero_image.url
        return None

    def get_gallery_urls(self, obj):
        request = self.context.get("request")
        urls = []
        for image_path in obj.gallery:
            # if request:
            #     urls.append(request.build_absolute_uri(f"/media/{image_path}"))
            # else:
            #     urls.append(f"/media/{image_path}")
            urls.append(image_path)
        return urls
    
    def get_coordinates(self, obj):
        if obj.latitude and obj.longitude:
            return {
                "latitude": obj.latitude,
                "longitude": obj.longitude
            }
        return None

    def get_nearby_attractions(self, obj):
        try:
            from django.conf import settings
            from utils.geo import get_nearby_queryset
            from django.core.cache import cache
            
            cache_key = f"nearby_attractions:{obj.id}"
            cached = cache.get(cache_key)
            if cached:
                return cached
            
            distance_km_limit = getattr(settings, "NEARBY_ATTRACTION_DISTANCE_KM", 10.0)
            nearby_qs = get_nearby_queryset(
                Attraction,
                (obj.latitude, obj.longitude),
                distance_km_limit
            )
            # Exclude self and limit to 5
            nearby = [a for a in nearby_qs if a.id != obj.id][:5]
            
            result = []
            for attraction in nearby:
                data = AttractionListSerializer(attraction, context=self.context).data
                data["distance_km"] = round(attraction.distance.km, 2) if hasattr(attraction, 'distance') else None
                result.append(data)
            
            cache.set(cache_key, result, 3600)  # Cache for 1 hour
            return result
        except Exception:
            return []

    def get_nearby_accommodations(self, obj):
        try:
            from apps.accommodations.models import Accommodation
            from utils.geo import get_nearby_queryset
            from django.conf import settings
            request = self.context.get("request")
            distance_km = getattr(settings, "NEARBY_ATTRACTION_DISTANCE_KM", 10.0)
            nearby = get_nearby_queryset(
                Accommodation,
                (obj.latitude, obj.longitude),
                distance_km
            )
            
            return [
                {
                    "id": acc.id,
                    "name": acc.name,
                    "type": acc.accommodation_type,
                    "rating": float(acc.rating),
                    "price_per_night": str(acc.price_per_night) if acc.price_per_night else None,
                    "distance_km": round(acc.distance.km, 2) if hasattr(acc, 'distance') else None,
                    "image": request.build_absolute_uri(acc.image.url) if acc.image else None
                }
                for acc in nearby[:5]
            ]
        except Exception as e:
            return []

    def get_weather(self, obj):
        from apps.weather.services import WeatherService
        from django.core.cache import cache
        import logging
        
        logger = logging.getLogger("weather")
        cache_key = f"weather:{obj.id}:{obj.latitude}:{obj.longitude}"
        
        cached_weather = cache.get(cache_key)
        if cached_weather:
            logger.info(f"Weather cache hit for attraction {obj.id}")
            return cached_weather
        
        try:
            service = WeatherService()
            weather = service.get_current_weather(obj.latitude, obj.longitude)
            
            cache_timeout = getattr(settings, "WEATHER_CACHE_TIMEOUT", 600)
            cache.set(cache_key, weather, cache_timeout)
            
            logger.info(
                f"Weather fetched and cached for attraction {obj.id}",
                extra={"lat": obj.latitude, "lon": obj.longitude}
            )
            return weather
        except Exception as e:
            logger.error(f"Weather fetch failed: {str(e)}")
            return {"error": "Weather data temporarily unavailable"}

    def get_available_transport(self, obj):
        try:
            providers = obj.transport_providers.filter(is_active=True)
            return [
                {
                    "id": p.id,
                    "name": p.name,
                    "type": p.provider_type,
                    "description": p.description,
                    "price_estimate": p.price_estimate,
                    "rating": float(p.rating),
                    "booking_url": p.booking_url
                }
                for p in providers
            ]
        except Exception as e:
            return []
    
    def get_reviews(self, obj):
        """Get recent approved reviews."""
        try:
            reviews = obj.reviews.filter(
                status="approved"
            ).select_related("user").order_by("-created_at")[:5]
            
            return [
                {
                    "id": review.id,
                    "user": review.user.username,
                    "rating": float(review.rating),
                    "title": review.title,
                    "body": review.body[:200],
                    "created_at": review.created_at.isoformat(),
                }
                for review in reviews
            ]
        except Exception as e:
            return []
        
        