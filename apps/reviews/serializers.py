"""Unified review serializers."""
from rest_framework import serializers
from django.db.models import Count, Avg
from django.contrib.contenttypes.models import ContentType
from .models import Review, ReviewHelpful, ReviewReport


class SubRatingsSerializer(serializers.Serializer):
    """Dynamic sub-ratings based on content type."""
    
    def get_fields(self):
        fields = super().get_fields()
        content_type = self.context.get('content_type')
        
        if content_type == 'attraction':
            fields.update({
                'value': serializers.DecimalField(max_digits=3, decimal_places=2, required=False),
                'accessibility': serializers.DecimalField(max_digits=3, decimal_places=2, required=False),
                'cleanliness': serializers.DecimalField(max_digits=3, decimal_places=2, required=False),
                'crowd_level': serializers.DecimalField(max_digits=3, decimal_places=2, required=False),
            })
        elif content_type == 'accommodation':
            fields.update({
                'location': serializers.DecimalField(max_digits=3, decimal_places=2, required=False),
                'service': serializers.DecimalField(max_digits=3, decimal_places=2, required=False),
                'cleanliness': serializers.DecimalField(max_digits=3, decimal_places=2, required=False),
                'comfort': serializers.DecimalField(max_digits=3, decimal_places=2, required=False),
                'value': serializers.DecimalField(max_digits=3, decimal_places=2, required=False),
            })
        elif content_type == 'transport':
            fields.update({
                'punctuality': serializers.DecimalField(max_digits=3, decimal_places=2, required=False),
                'comfort': serializers.DecimalField(max_digits=3, decimal_places=2, required=False),
                'safety': serializers.DecimalField(max_digits=3, decimal_places=2, required=False),
                'value': serializers.DecimalField(max_digits=3, decimal_places=2, required=False),
            })
        
        return fields


class ReviewSerializer(serializers.ModelSerializer):
    """Unified review serializer."""
    user_name = serializers.CharField(source="user.username", read_only=True)
    user_avatar = serializers.SerializerMethodField()
    is_owner = serializers.SerializerMethodField()
    content_type_name = serializers.SerializerMethodField()
    has_user_voted = serializers.SerializerMethodField()
    user_vote = serializers.SerializerMethodField()
    
    class Meta:
        model = Review
        fields = [
            "id", "user", "user_name", "user_avatar",
            "content_type", "object_id", "content_type_name",
            "rating", "title", "body",
            "visit_type", "visit_date", "is_verified_visit",
            "status", "is_featured",
            "helpful_count", "not_helpful_count",
            "sub_ratings", "images",
            "admin_response", "admin_response_at",
            "has_user_voted", "user_vote",
            "created_at", "updated_at", "is_owner"
        ]
        read_only_fields = [
            "id", "user", "status", "is_featured",
            "helpful_count", "not_helpful_count",
            "admin_response", "admin_response_at",
            "created_at", "updated_at"
        ]
    
    def get_user_avatar(self, obj):
        if obj.user.avatar:
            request = self.context.get("request")
            if request:
                return request.build_absolute_uri(obj.user.avatar.url)
            return obj.user.avatar.url
        return None
    
    def get_is_owner(self, obj):
        request = self.context.get("request")
        return request and request.user == obj.user
    
    def get_content_type_name(self, obj):
        return obj.content_type.model if obj.content_type else None
    
    def get_has_user_voted(self, obj):
        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            return False
        return ReviewHelpful.objects.filter(
            review=obj, user=request.user
        ).exists()
    
    def get_user_vote(self, obj):
        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            return None
        vote = ReviewHelpful.objects.filter(
            review=obj, user=request.user
        ).first()
        return vote.is_helpful if vote else None
    
    def create(self, validated_data):
        validated_data["user"] = self.context["request"].user
        validated_data["ip_address"] = self.get_client_ip(self.context["request"])
        validated_data["user_agent"] = self.context["request"].META.get(
            "HTTP_USER_AGENT", ""
        )
        return super().create(validated_data)
    
    @staticmethod
    def get_client_ip(request):
        x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
        if x_forwarded_for:
            return x_forwarded_for.split(",")[0].strip()
        return request.META.get("REMOTE_ADDR")


class ReviewListSerializer(serializers.Serializer):
    """Serializer for review list with statistics."""
    stats = serializers.SerializerMethodField()
    reviews = ReviewSerializer(many=True)
    
    def get_stats(self, obj):
        if not obj:
            return {}
        return {
            "total_reviews": obj.count() if hasattr(obj, 'count') else 0,
            "average_rating": round(float(
                obj.aggregate(Avg('rating'))['rating__avg'] or 0
            ), 2),
            "rating_distribution": self.get_rating_distribution(obj),
        }
    
    def get_rating_distribution(self, queryset):
        distribution = {}
        for i in range(1, 6):
            distribution[str(i)] = queryset.filter(
                rating__gte=i, rating__lt=i+1
            ).count()
        return distribution