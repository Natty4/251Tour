"""Admin configuration with modern dashboard UI."""



"""Consolidated admin configuration for the dashboard."""
from django.contrib import admin
from django.contrib.admin import AdminSite
from django.template.response import TemplateResponse
from django.urls import path
from django.utils.html import format_html
from django.utils import timezone
from django.db.models import Count, Avg, Sum, Q
from django.db.models.functions import TruncDate
from django.http import JsonResponse, HttpResponse
from datetime import timedelta
import csv

from .models import AdminSettings, AccessLevel, DashboardWidget, AuditLog



class SYSAdminSite(AdminSite):
    """Custom admin site with analytics dashboard."""
    site_header = "SYS Administration"
    site_title = "SYS Portal"
    index_title = "Dashboard"
    site_url = "/swagger/"
    
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('analytics/', self.admin_view(self.analytics_view), name='analytics'),
            path('analytics/data/', self.admin_view(self.analytics_data), name='analytics_data'),
            path('reports/', self.admin_view(self.reports_view), name='reports'),
            path('moderation/', self.admin_view(self.moderation_view), name='moderation'),
            path('export/reviews/', self.admin_view(self.export_reviews), name='export_reviews'),
        ]
        return custom_urls + urls
    
    def index(self, request, extra_context=None):
        """Override index to show dashboard with analytics."""
        extra_context = extra_context or {}
        
        end_date = timezone.now()
        start_date = end_date - timedelta(days=30)
        
        # Import models lazily
        from apps.attractions.models import Attraction, City, Category
        from apps.accommodations.models import Accommodation
        from apps.transport.models import TransportProvider
        from apps.reviews.models import Review
        from apps.users.models import User
        
        # Quick stats
        extra_context.update({
            'total_attractions': Attraction.objects.filter(is_deleted=False).count(),
            'active_attractions': Attraction.objects.filter(
                status__in=['active', 'featured'],
                is_deleted=False
            ).count(),
            'total_accommodations': Accommodation.objects.filter(is_deleted=False).count(),
            'total_transport': TransportProvider.objects.filter(is_deleted=False).count(),
            'total_users': User.objects.filter(is_active=True).count(),
            'total_reviews': Review.objects.filter(
                status='approved', is_deleted=False
            ).count(),
            'pending_reviews': Review.objects.filter(
                status='pending', is_deleted=False
            ).count(),
            'flagged_reviews': Review.objects.filter(
                status__in=['flagged', 'spam'], is_deleted=False
            ).count(),
            'total_cities': City.objects.count(),
            'total_categories': Category.objects.count(),
            'settings': AdminSettings.get_settings(),
            'recent_reviews': Review.objects.filter(
                is_deleted=False
            ).select_related('user', 'content_type').order_by('-created_at')[:10],
            'recent_attractions': Attraction.objects.filter(
                is_deleted=False
            ).select_related('city').order_by('-created_at')[:5],
            'recent_users': User.objects.filter(
                is_active=True
            ).order_by('-date_joined')[:5],
        })
        
        return super().index(request, extra_context)
    
    def analytics_view(self, request):
        """Full analytics dashboard view."""
        from apps.attractions.models import Attraction, City
        from apps.reviews.models import Review
        from apps.users.models import User
        
        context = {
            **self.each_context(request),
            'title': 'Analytics Dashboard',
            'total_attractions': Attraction.objects.filter(is_deleted=False).count(),
            'total_reviews': Review.objects.filter(is_deleted=False).count(),
            'total_users': User.objects.count(),
            'settings': AdminSettings.get_settings(),
        }
        return TemplateResponse(request, "admin/analytics.html", context)
    
    def analytics_data(self, request):
        """API endpoint for analytics data."""
        from apps.attractions.models import Attraction, City, Category
        from apps.accommodations.models import Accommodation
        from apps.transport.models import TransportProvider
        from apps.reviews.models import Review
        from apps.users.models import User
        
        days = int(request.GET.get('days', 30))
        end_date = timezone.now()
        start_date = end_date - timedelta(days=days)
        
        data = {
            'attractions': {
                'total': Attraction.objects.filter(is_deleted=False).count(),
                'by_status': list(
                    Attraction.objects.filter(is_deleted=False)
                    .values('status').annotate(count=Count('id'))
                ),
                'by_category': list(
                    Category.objects.annotate(
                        count=Count('attractions')
                    ).values('name', 'count').order_by('-count')[:10]
                ),
                'by_city': list(
                    City.objects.annotate(
                        count=Count('attractions')
                    ).values('name', 'country', 'count').order_by('-count')[:10]
                ),
                'daily_created': list(
                    Attraction.objects.filter(
                        created_at__gte=start_date,
                        is_deleted=False
                    ).annotate(date=TruncDate('created_at'))
                    .values('date').annotate(count=Count('id'))
                    .order_by('date')
                ),
            },
            'reviews': {
                'total': Review.objects.filter(is_deleted=False).count(),
                'average_rating': float(
                    Review.objects.filter(
                        status='approved', is_deleted=False
                    ).aggregate(Avg('rating'))['rating__avg'] or 0
                ),
                'by_status': list(
                    Review.objects.filter(is_deleted=False)
                    .values('status').annotate(count=Count('id'))
                ),
                'by_rating': list(
                    Review.objects.filter(
                        status='approved', is_deleted=False
                    ).values('rating').annotate(count=Count('id'))
                    .order_by('rating')
                ),
                'daily_created': list(
                    Review.objects.filter(
                        created_at__gte=start_date, is_deleted=False
                    ).annotate(date=TruncDate('created_at'))
                    .values('date').annotate(count=Count('id'))
                    .order_by('date')
                ),
                'pending_count': Review.objects.filter(
                    status='pending', is_deleted=False
                ).count(),
            },
            'users': {
                'total': User.objects.count(),
                'active': User.objects.filter(is_active=True).count(),
                'by_role': list(
                    User.objects.values('role').annotate(count=Count('id'))
                ),
                'daily_joined': list(
                    User.objects.filter(date_joined__gte=start_date)
                    .annotate(date=TruncDate('date_joined'))
                    .values('date').annotate(count=Count('id'))
                    .order_by('date')
                ),
            },
            'accommodations': {
                'total': Accommodation.objects.filter(is_deleted=False).count(),
                'active': Accommodation.objects.filter(
                    is_active=True, is_deleted=False
                ).count(),
                'by_type': list(
                    Accommodation.objects.filter(is_deleted=False)
                    .values('accommodation_type').annotate(count=Count('id'))
                ),
            },
            'transport': {
                'total': TransportProvider.objects.filter(is_deleted=False).count(),
                'active': TransportProvider.objects.filter(
                    is_active=True, is_deleted=False
                ).count(),
                'by_type': list(
                    TransportProvider.objects.filter(is_deleted=False)
                    .values('provider_type').annotate(count=Count('id'))
                ),
            },
        }
        
        return JsonResponse(data)
    
    def reports_view(self, request):
        """Generate reports."""
        context = {
            **self.each_context(request),
            'title': 'Reports',
            'settings': AdminSettings.get_settings(),
        }
        return TemplateResponse(request, "admin/reports.html", context)
    
    def moderation_view(self, request):
        """Review moderation queue."""
        from apps.reviews.models import Review
        
        context = {
            **self.each_context(request),
            'title': 'Content Moderation',
            'pending_reviews': Review.objects.filter(
                status='pending', is_deleted=False
            ).select_related('user', 'content_type').order_by('-created_at')[:50],
            'flagged_reviews': Review.objects.filter(
                status__in=['flagged', 'spam'], is_deleted=False
            ).select_related('user', 'content_type').order_by('-created_at')[:50],
            'recent_approved': Review.objects.filter(
                status='approved', is_deleted=False
            ).select_related('user', 'content_type').order_by('-created_at')[:20],
            'settings': AdminSettings.get_settings(),
        }
        return TemplateResponse(request, "admin/moderation.html", context)
    
    def export_reviews(self, request):
        """Export reviews to CSV."""
        from apps.reviews.models import Review
        
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = (
            f'attachment; filename="reviews_export_{timezone.now().date()}.csv"'
        )
        
        writer = csv.writer(response)
        writer.writerow([
            'ID', 'User', 'Content Type', 'Object ID',
            'Rating', 'Title', 'Body', 'Status',
            'Visit Type', 'Visit Date', 'Created At'
        ])
        
        reviews = Review.objects.filter(is_deleted=False).select_related(
            'user', 'content_type'
        ).iterator()
        
        for review in reviews:
            writer.writerow([
                str(review.id), review.user.email,
                review.content_type.model, review.object_id,
                review.rating, review.title, review.body[:500],
                review.status, review.visit_type,
                review.visit_date, review.created_at.isoformat()
            ])
        
        return response

# Create admin site instance
admin_site = SYSAdminSite(name='sys_admin')


class AdminSettingsAdmin(admin.ModelAdmin):
    """Admin settings with custom dashboard view."""
    
    list_display = [
        "site_name", "nearby_distance_km", "default_ai_provider",
        "maintenance_mode", "updated_at"
    ]
    
    fieldsets = (
        ("General", {
            "fields": ("site_name", "site_logo", "meta_title", "meta_description")
        }),
        ("Nearby Attractions", {
            "fields": ("nearby_distance_km", "nearby_max_results"),
            "classes": ("collapse",),
        }),
        ("Weather Settings", {
            "fields": ("weather_cache_minutes",),
            "classes": ("collapse",),
        }),
        ("AI Configuration", {
            "fields": ("default_ai_provider", "ai_max_tokens"),
            "classes": ("collapse",),
        }),
        ("Rate Limiting", {
            "fields": ("api_rate_limit_per_minute", "authenticated_rate_limit"),
            "classes": ("collapse",),
        }),
        ("Featured Content", {
            "fields": ("max_featured_attractions",),
            "classes": ("collapse",),
        }),
        ("Maintenance", {
            "fields": ("maintenance_mode",),
            "classes": ("collapse",),
        }),
    )
    
    def has_add_permission(self, request):
        return not AdminSettings.objects.exists()
    
    def has_delete_permission(self, request, obj=None):
        return False
    
    def changelist_view(self, request, extra_context=None):
        settings_obj = AdminSettings.get_settings()
        return self.change_view(
            request, str(settings_obj.pk), extra_context=extra_context
        )
admin_site.register(AdminSettings, AdminSettingsAdmin)


class AccessLevelAdmin(admin.ModelAdmin):
    """Manage access levels."""
    
    list_display = [
        "role", "permission", "can_manage_attractions",
        "can_manage_users", "can_manage_settings",
        "can_view_analytics", "api_access"
    ]
    list_editable = [
        "permission", "can_manage_attractions",
        "can_manage_users", "can_manage_settings",
        "can_view_analytics", "api_access"
    ]
    list_filter = ["permission", "can_view_analytics"]
    search_fields = ["role"]
    
    fieldsets = (
        ("Role Info", {
            "fields": ("role", "permission")
        }),
        ("Permissions", {
            "fields": (
                "can_manage_attractions", "can_manage_accommodations",
                "can_manage_transport", "can_manage_users",
                "can_manage_settings", "can_view_analytics",
                "can_moderate_reviews", "can_manage_reviews"
            )
        }),
        ("API Access", {
            "fields": ("api_access", "max_api_requests_per_hour")
        }),
    )
admin_site.register(AccessLevel, AccessLevelAdmin)

class DashboardWidgetAdmin(admin.ModelAdmin):
    """Manage dashboard widgets."""
    
    list_display = ["name", "widget_type", "title", "order", "is_active"]
    list_editable = ["order", "is_active"]
    list_filter = ["widget_type", "is_active"]
    search_fields = ["name", "title"]  
admin_site.register(DashboardWidget, DashboardWidgetAdmin)

class AuditLogAdmin(admin.ModelAdmin):
    """View audit logs."""
    
    list_display = ["user", "action", "model_name", "object_id", "created_at"]
    list_filter = ["action", "model_name", "created_at"]
    search_fields = ["user__email", "model_name", "object_id"]
    readonly_fields = ["user", "action", "model_name", "object_id", "details", "ip_address"]
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser   
admin_site.register(AuditLog, AuditLogAdmin) 
  
  
  
  
  
  
"""Attraction admin with dashboard integration."""

from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Count
from django.urls import reverse
from apps.attractions.models import (
    Attraction, City, Category,
    SafetyAndHealth, CultureAndEtiquette,
    HealthGuide, EntryRequirement
)

class SafetyAndHealthInline(admin.StackedInline):
    model = SafetyAndHealth
    can_delete = False
    extra = 0
    max_num = 1
    classes = ['collapse']
    fk_name = 'attraction'  # Explicit FK reference


class CultureAndEtiquetteInline(admin.StackedInline):
    model = CultureAndEtiquette
    can_delete = False
    extra = 0
    max_num = 1
    classes = ['collapse']
    fk_name = 'attraction'  # Explicit FK reference


class HealthGuideInline(admin.StackedInline):
    model = HealthGuide
    can_delete = False
    extra = 0
    max_num = 1
    classes = ['collapse']
    fk_name = 'attraction'  # Explicit FK reference


class EntryRequirementInline(admin.StackedInline):
    model = EntryRequirement
    can_delete = False
    extra = 0
    max_num = 1
    classes = ['collapse']
    fk_name = 'attraction'  # Explicit FK reference


class CityAdmin(admin.ModelAdmin):
    list_display = ["name", "country", "attraction_count", "timezone", "created_at"]
    list_filter = ["country", "timezone"]
    search_fields = ["name", "country", "description"]
    
    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            _attraction_count=Count('attractions')
        )
    
    def attraction_count(self, obj):
        count = obj._attraction_count if hasattr(obj, '_attraction_count') else obj.attractions.count()
        url = reverse('admin:attractions_attraction_changelist')
        return format_html(
            '<a href="{}?city__id__exact={}">{} attractions</a>',
            url, obj.id, count
        )
    attraction_count.short_description = "Attractions"
    attraction_count.admin_order_field = "_attraction_count"
    
    fieldsets = (
        ("Basic Info", {
            "fields": ("name", "country", "description")
        }),
        ("Location", {
            "fields": ("latitude", "longitude")
        }),
        ("Media", {
            "fields": ("image",)
        }),
        ("Travel Info", {
            "fields": ("timezone", "language", "currency", "power_outlet"),
            "classes": ("collapse",),
        }),
    )
admin_site.register(City, CityAdmin)

class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "icon", "attraction_count", "description_preview"]
    search_fields = ["name", "description"]
    
    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            _attraction_count=Count('attractions')
        )
    
    def attraction_count(self, obj):
        return obj._attraction_count if hasattr(obj, '_attraction_count') else obj.attractions.count()
    attraction_count.short_description = "Attractions"
    attraction_count.admin_order_field = "_attraction_count"
    
    def description_preview(self, obj):
        return obj.description[:100] + "..." if len(obj.description) > 100 else obj.description
    description_preview.short_description = "Description"
admin_site.register(Category, CategoryAdmin)

class AttractionAdmin(admin.ModelAdmin):
    """Enhanced Attraction Admin."""
    
    list_display = [
        "name", "city_preview", "category_list",
        "rating_badge", "status", "is_featured",
        "price_range", "hero_preview", "updated_at"
    ]
    list_filter = [
        "status", "is_featured", "city", "categories",
        "price_range", "created_at"
    ]
    search_fields = [
        "name", "description", "short_description",
        "address", "city__name"
    ]
    list_editable = ["is_featured", "price_range"]  # Removed 'status' from list_editable
    list_per_page = 25
    list_select_related = ["city"]
    prepopulated_fields = {"slug": ("name",)}
    
    inlines = [
        SafetyAndHealthInline,
        CultureAndEtiquetteInline,
        HealthGuideInline,
        EntryRequirementInline,
    ]
    
    fieldsets = (
        ("Basic Info", {
            "fields": (
                "name", "slug", "description", "short_description",
                "city", "categories"
            )
        }),
        ("Location", {
            "fields": ("latitude", "longitude", "address"),
            "classes": ("collapse",),
        }),
        ("Media", {
            "fields": ("hero_image", "gallery", "video_url"),
            "classes": ("collapse",),
        }),
        ("Details", {
            "fields": (
                "rating", "review_count", "price_range",
                "opening_hours", "duration_minutes",
                "best_time_to_visit", "peak_hours"
            ),
            "classes": ("collapse",),
        }),
        ("Status & Ordering", {
            "fields": ("status", "is_featured", "featured_order"),
        }),
    )
    
    def city_preview(self, obj):
        if obj.city:
            url = reverse('admin:attractions_city_change', args=[obj.city.id])
            return format_html(
                '<a href="{}">{}, {}</a>',
                url, obj.city.name, obj.city.country
            )
        return "-"
    city_preview.short_description = "City"
    city_preview.admin_order_field = "city__name"
    
    def category_list(self, obj):
        return ", ".join([cat.name for cat in obj.categories.all()[:3]])
    category_list.short_description = "Categories"
    
    def rating_badge(self, obj):
        if obj.rating:
            color = "green" if obj.rating >= 4 else "orange" if obj.rating >= 3 else "red"
            return format_html(
                '<span style="color: {}; font-weight: bold;">{} ⭐</span>',
                color, round(float(obj.rating), 1)
            )
        return "-"
    rating_badge.short_description = "Rating"
    rating_badge.admin_order_field = "rating"
    
    def hero_preview(self, obj):
        if obj.hero_image:
            return format_html(
                '<img src="{}" style="width: 80px; height: 60px; '
                'object-fit: cover; border-radius: 8px;" />',
                obj.hero_image.url
            )
        return format_html('<span style="color: #999;">No image</span>')
    hero_preview.short_description = "Hero Image"
admin_site.register(Attraction, AttractionAdmin) 


"""Accommodation admin."""
from django.contrib import admin
from apps.accommodations.models import Accommodation

class AccommodationAdmin(admin.ModelAdmin):
    list_display = [
        "name", "accommodation_type", "city", "rating",
        "price_per_night", "is_active", "updated_at"
    ]
    list_filter = ["accommodation_type", "is_active", "city", "country"]
    search_fields = ["name", "description", "city"]
    list_editable = ["is_active"]
    prepopulated_fields = {"slug": ("name",)}
admin_site.register(Accommodation, AccommodationAdmin) 
  
  
  
  

"""Transport admin."""
from django.contrib import admin
from apps.transport.models import TransportProvider


class TransportProviderAdmin(admin.ModelAdmin):
    list_display = [
        "name", "provider_type", "city", "rating",
        "price_estimate", "is_active", "updated_at"
    ]
    list_filter = ["provider_type", "is_active", "city"]
    search_fields = ["name", "description", "city"]
    list_editable = ["is_active"]
    filter_horizontal = ["attractions"]
    prepopulated_fields = {"slug": ("name",)}

admin_site.register(TransportProvider, TransportProviderAdmin) 




"""User admin with dashboard integration."""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from apps.users.models import User


class UserAdmin(BaseUserAdmin):
    """Custom user admin with role management."""

    list_display = [
        "email", "username", "role", "is_active", 
        "date_joined", "last_login", "avatar_preview"
    ]
    list_filter = ["role", "is_active", "is_staff", "date_joined"]
    search_fields = ["email", "username", "first_name", "last_name"]
    ordering = ["-date_joined"]

    fieldsets = BaseUserAdmin.fieldsets + (
        ("Profile", {"fields": ("role", "phone", "avatar", "bio")}),
    )

    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("email", "username", "password1", "password2", "role"),
        }),
    )

    def avatar_preview(self, obj):
        if obj.avatar:
            return format_html(
                '<img src="{}" style="width: 40px; height: 40px; border-radius: 50%;" />',
                obj.avatar.url
            )
        return "No avatar"
    avatar_preview.short_description = "Avatar"

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        # Superusers see all, managers see non-admin users
        if not request.user.is_superuser:
            qs = qs.exclude(role=User.Role.ADMIN)
        return qs

    def has_delete_permission(self, request, obj=None):
        # Only admins can delete users
        if obj and obj.role == User.Role.ADMIN and not request.user.is_superuser:
            return False
        return super().has_delete_permission(request, obj)

admin_site.register(User, UserAdmin)



"""Review admin with moderation tools."""
from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone
from django.urls import reverse
from django.db.models import Count, Avg, Q
from apps.reviews.models import Review, ReviewReport, ReviewHelpful


class ReviewReportInline(admin.TabularInline):
    model = ReviewReport
    extra = 0
    readonly_fields = ["reporter", "reason", "details", "resolved"]
    can_delete = False
    
    def has_add_permission(self, request, obj=None):
        return False


class ReviewAdmin(admin.ModelAdmin):
    """Comprehensive review management with moderation."""
    
    list_display = [
        "user_preview", "content_type_icon", "rating_stars",
        "title_preview", "status_badge", "helpful_count",
        "report_count", "created_at", "moderation_actions"
    ]
    list_filter = [
        "status", "content_type", "rating",
        "is_verified_visit", "is_featured",
        "created_at"
    ]
    search_fields = [
        "title", "body", "user__email",
        "user__username"
    ]
    readonly_fields = [
        "id", "user", "content_type", "object_id",
        "ip_address", "user_agent",
        "created_at", "updated_at",
        "helpful_count", "not_helpful_count",
        "report_count"
    ]
    list_per_page = 50
    list_select_related = ["user", "content_type"]
    inlines = [ReviewReportInline]
    actions = [
        "approve_reviews",
        "reject_reviews",
        "flag_for_review",
        "mark_as_spam",
        "feature_reviews",
        "unfeature_reviews"
    ]
    
    fieldsets = (
        ("Review Info", {
            "fields": (
                "id", "user", "content_type", "object_id",
                "status", "is_featured", "is_verified_visit"
            )
        }),
        ("Content", {
            "fields": ("title", "body", "rating", "sub_ratings"),
            "classes": ("wide",)
        }),
        ("Visit Details", {
            "fields": ("visit_type", "visit_date"),
            "classes": ("collapse",)
        }),
        ("Media", {
            "fields": ("images",),
            "classes": ("collapse",)
        }),
        ("Engagement", {
            "fields": (
                "helpful_count", "not_helpful_count",
                "report_count"
            ),
            "classes": ("collapse",)
        }),
        ("Admin Response", {
            "fields": (
                "admin_response", "admin_response_by",
                "admin_response_at"
            ),
            "classes": ("collapse",)
        }),
        ("Moderation", {
            "fields": (
                "moderated_by", "moderated_at",
                "moderation_notes"
            ),
            "classes": ("collapse",)
        }),
        ("Technical", {
            "fields": ("ip_address", "user_agent"),
            "classes": ("collapse",)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'user', 'content_type'
        ).annotate(
            report_count_annotated=Count('reports', filter=Q(reports__resolved=False))
        )
    
    def user_preview(self, obj):
        if obj.user:
            url = reverse('admin:users_user_change', args=[obj.user.id])
            return format_html(
                '<a href="{}"><strong>{}</strong></a><br>'
                '<small style="color: #666;">{}</small>',
                url, obj.user.username, obj.user.email
            )
        return "Anonymous"
    user_preview.short_description = "User"
    user_preview.admin_order_field = "user__username"
    
    def content_type_icon(self, obj):
        icons = {
            'attraction': '🏛️',
            'accommodation': '🏨',
            'transport': '🚇',
        }
        icon = icons.get(obj.content_type.model, '📝')
        return format_html(
            '{} <span style="color: #666;">{}</span>',
            icon, obj.content_type.model.title()
        )
    content_type_icon.short_description = "Type"
    content_type_icon.admin_order_field = "content_type__model"
    
    def rating_stars(self, obj):
        stars = "★" * int(round(float(obj.rating)))
        empty = "☆" * (5 - int(round(float(obj.rating))))
        return format_html(
            '<span style="color: #f0ad4e; font-size: 16px;">{}</span>'
            '<span style="color: #ccc;">{}</span> '
            '<small style="color: #666;">{}</small>',
            stars, empty, round(float(obj.rating), 1)
        )
    rating_stars.short_description = "Rating"
    rating_stars.admin_order_field = "rating"
    
    def title_preview(self, obj):
        if obj.title:
            return obj.title[:100] + "..." if len(obj.title) > 100 else obj.title
        return format_html(
            '<span style="color: #999;">No title</span>'
        )
    title_preview.short_description = "Title"
    
    def status_badge(self, obj):
        colors = {
            'pending': '#f0ad4e',
            'approved': '#5cb85c',
            'rejected': '#d9534f',
            'flagged': '#f0ad4e',
            'spam': '#d9534f'
        }
        color = colors.get(obj.status, '#999')
        return format_html(
            '<span style="display: inline-block; padding: 4px 8px; '
            'background: {}; color: white; border-radius: 12px; '
            'font-size: 12px; font-weight: 500;">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = "Status"
    status_badge.admin_order_field = "status"
    
    def moderation_actions(self, obj):
        if obj.status in ['pending', 'flagged']:
            return format_html(
                '<a class="button" href="{}" style="background: #5cb85c; '
                'color: white; padding: 4px 8px; border-radius: 4px; '
                'margin-right: 4px;">Approve</a>'
                '<a class="button" href="#" style="background: #d9534f; '
                'color: white; padding: 4px 8px; border-radius: 4px;">Reject</a>',
                reverse('admin:approve_review', args=[obj.id])
            )
        return "-"
    moderation_actions.short_description = "Actions"
    
    # Custom admin actions
    def approve_reviews(self, request, queryset):
        updated = queryset.filter(
            status__in=['pending', 'flagged']
        ).update(
            status='approved',
            moderated_by=request.user,
            moderated_at=timezone.now()
        )
        self.message_user(request, f"{updated} reviews approved.")
    approve_reviews.short_description = "✅ Approve selected reviews"
    
    def reject_reviews(self, request, queryset):
        updated = queryset.filter(
            status__in=['pending', 'flagged']
        ).update(
            status='rejected',
            moderated_by=request.user,
            moderated_at=timezone.now()
        )
        self.message_user(request, f"{updated} reviews rejected.")
    reject_reviews.short_description = "❌ Reject selected reviews"
    
    def flag_for_review(self, request, queryset):
        updated = queryset.update(status='flagged')
        self.message_user(request, f"{updated} reviews flagged for review.")
    flag_for_review.short_description = "🏴 Flag for review"
    
    def mark_as_spam(self, request, queryset):
        updated = queryset.update(
            status='spam',
            moderated_by=request.user,
            moderated_at=timezone.now()
        )
        self.message_user(request, f"{updated} reviews marked as spam.")
    mark_as_spam.short_description = "🗑️ Mark as spam"
    
    def feature_reviews(self, request, queryset):
        updated = queryset.update(is_featured=True)
        self.message_user(request, f"{updated} reviews featured.")
    feature_reviews.short_description = "⭐ Feature selected reviews"
    
    def unfeature_reviews(self, request, queryset):
        updated = queryset.update(is_featured=False)
        self.message_user(request, f"{updated} reviews unfeatured.")
    unfeature_reviews.short_description = "Unfeature selected reviews"
    
    class Media:
        css = {
            'all': ('admin/css/review_admin.css',)
        }
        js = ('admin/js/review_admin.js',)
admin_site.register(Review, ReviewAdmin)

class ReviewReportAdmin(admin.ModelAdmin):
    list_display = [
        "review_preview", "reporter", "reason",
        "resolved", "created_at"
    ]
    list_filter = ["resolved", "reason"]
    readonly_fields = ["review", "reporter", "reason", "details"]
    
    def review_preview(self, obj):
        if obj.review:
            return format_html(
                '<a href="{}">{}</a>',
                reverse('admin:reviews_review_change', args=[obj.review.id]),
                str(obj.review)[:100]
            )
        return "-"
    review_preview.short_description = "Review"
admin_site.register(ReviewReport, ReviewReportAdmin)   
    
# from django.contrib import admin
# from django.template.response import TemplateResponse
# from django.urls import path
# from django.utils.html import format_html

# from .models import AdminSettings, AccessLevel


# @admin.register(AdminSettings)
# class AdminSettingsAdmin(admin.ModelAdmin):
#     """Admin settings with custom dashboard view."""

#     list_display = ["site_name", "nearby_distance_km", "default_ai_provider", "maintenance_mode", "updated_at"]

#     fieldsets = (
#         ("Nearby Attractions", {
#             "fields": ("nearby_distance_km", "nearby_max_results"),
#             "classes": ("collapse",),
#         }),
#         ("Weather Settings", {
#             "fields": ("weather_cache_minutes",),
#             "classes": ("collapse",),
#         }),
#         ("AI Configuration", {
#             "fields": ("default_ai_provider", "ai_max_tokens"),
#             "classes": ("collapse",),
#         }),
#         ("Rate Limiting", {
#             "fields": ("api_rate_limit_per_minute", "authenticated_rate_limit"),
#             "classes": ("collapse",),
#         }),
#         ("Featured Content", {
#             "fields": ("max_featured_attractions",),
#             "classes": ("collapse",),
#         }),
#         ("Maintenance", {
#             "fields": ("maintenance_mode",),
#             "classes": ("collapse",),
#         }),
#         ("Branding", {
#             "fields": ("site_name", "site_logo"),
#             "classes": ("collapse",),
#         }),
#     )

#     def has_add_permission(self, request):
#         # Only allow one instance
#         return not AdminSettings.objects.exists()

#     def has_delete_permission(self, request, obj=None):
#         return False

#     def changelist_view(self, request, extra_context=None):
#         # Redirect to change view if settings exist
#         settings_obj = AdminSettings.get_settings()
#         return self.change_view(request, str(settings_obj.pk), extra_context=extra_context)


# @admin.register(AccessLevel)
# class AccessLevelAdmin(admin.ModelAdmin):
#     """Manage access levels from admin."""

#     list_display = [
#         "role", "permission", "can_manage_attractions",
#         "can_manage_users", "can_manage_settings", "can_view_analytics"
#     ]
#     list_editable = [
#         "permission", "can_manage_attractions",
#         "can_manage_users", "can_manage_settings", "can_view_analytics"
#     ]
#     list_filter = ["permission"]
#     search_fields = ["role"]
