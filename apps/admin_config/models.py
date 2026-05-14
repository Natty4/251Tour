"""Admin configuration models for dashboard settings."""

from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth import get_user_model
User = get_user_model()

class AdminSettings(models.Model):
    """Global admin settings configurable from the dashboard."""

    # Nearby attractions threshold
    nearby_distance_km = models.DecimalField(
        max_digits=6, decimal_places=2, default=10.0,
        validators=[MinValueValidator(0.1)],
        help_text="Maximum distance in km for nearby attractions"
    )
    nearby_max_results = models.PositiveIntegerField(
        default=5,
        help_text="Maximum number of nearby attractions to show"
    )

    # Weather settings
    weather_cache_minutes = models.PositiveIntegerField(
        default=10,
        help_text="How long to cache weather data (minutes)"
    )

    # AI settings
    default_ai_provider = models.CharField(
        max_length=20, default="openai",
        choices=[
            ("openai", "OpenAI"),
            ("gemini", "Google Gemini"),
            ("xai", "xAI (Grok)"),
        ],
        help_text="Default AI provider for content generation"
    )
    ai_max_tokens = models.PositiveIntegerField(
        default=500,
        help_text="Max tokens for AI responses"
    )

    # Rate limiting
    api_rate_limit_per_minute = models.PositiveIntegerField(
        default=100,
        help_text="API requests per minute for anonymous users"
    )
    authenticated_rate_limit = models.PositiveIntegerField(
        default=1000,
        help_text="API requests per day for authenticated users"
    )

    # Featured attractions
    max_featured_attractions = models.PositiveIntegerField(
        default=10,
        help_text="Maximum number of featured attractions to display"
    )

    # Maintenance
    maintenance_mode = models.BooleanField(
        default=False,
        help_text="Enable maintenance mode (read-only API)"
    )

    # Branding
    site_name = models.CharField(max_length=100, default="Tour251")
    site_logo = models.ImageField(upload_to="admin/", blank=True, null=True)
    
    # SEO
    meta_title = models.CharField(max_length=255, blank=True)
    meta_description = models.TextField(blank=True)

    # Singleton pattern
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    updated_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True
    )

    class Meta:
        verbose_name = "Admin Settings"
        verbose_name_plural = "Admin Settings"

    def save(self, *args, **kwargs):
        self.pk = 1  # Ensure singleton
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        pass  # Prevent deletion

    @classmethod
    def get_settings(cls):
        """Get or create the singleton settings instance."""
        obj, created = cls.objects.get_or_create(pk=1)
        return obj

    def __str__(self):
        return f"Admin Settings (updated {self.updated_at.strftime('%Y-%m-%d %H:%M')})"


class AccessLevel(models.Model):
    """Define access levels for different user roles."""

    class Permission(models.TextChoices):
        VIEW = "view", "View Only"
        EDIT = "edit", "Edit Content"
        MANAGE = "manage", "Manage Users"
        ADMIN = "admin", "Full Admin"

    role = models.CharField(max_length=20, unique=True)
    permission = models.CharField(
        max_length=20, 
        choices=Permission.choices,
        default=Permission.VIEW
    )
    can_manage_attractions = models.BooleanField(default=False)
    can_manage_accommodations = models.BooleanField(default=False)
    can_manage_transport = models.BooleanField(default=False)
    can_manage_users = models.BooleanField(default=False)
    can_manage_settings = models.BooleanField(default=False)
    can_view_analytics = models.BooleanField(default=False)
    can_moderate_reviews = models.BooleanField(default=False)
    can_manage_reviews = models.BooleanField(default=False)
    
    # API access
    api_access = models.BooleanField(default=True)
    max_api_requests_per_hour = models.PositiveIntegerField(
        default=1000,
        validators=[MinValueValidator(1), MaxValueValidator(10000)]
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Access Level"
        verbose_name_plural = "Access Levels"
        ordering = ["permission"]

    def __str__(self):
        return f"{self.role} - {self.get_permission_display()}"


class DashboardWidget(models.Model):
    """Customizable dashboard widgets."""
    
    WIDGET_TYPES = [
        ("stats", "Statistics"),
        ("chart", "Chart"),
        ("list", "List"),
        ("actions", "Quick Actions"),
        ("notifications", "Notifications"),
    ]
    
    name = models.CharField(max_length=100)
    widget_type = models.CharField(max_length=20, choices=WIDGET_TYPES)
    title = models.CharField(max_length=200)
    config = models.JSONField(default=dict, help_text="Widget configuration")
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    visible_to = models.JSONField(
        default=list,
        help_text="List of roles that can see this widget"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Dashboard Widget"
        verbose_name_plural = "Dashboard Widgets"
        ordering = ["order", "name"]
    
    def __str__(self):
        return self.title


class AuditLog(models.Model):
    """Audit log for tracking admin actions."""
    
    ACTION_CHOICES = [
        ("create", "Created"),
        ("update", "Updated"),
        ("delete", "Deleted"),
        ("login", "Logged In"),
        ("logout", "Logged Out"),
        ("settings_change", "Changed Settings"),
        ("moderation", "Moderation Action"),
    ]
    
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    model_name = models.CharField(max_length=100, blank=True)
    object_id = models.CharField(max_length=100, blank=True)
    details = models.JSONField(default=dict)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    
    class Meta:
        verbose_name = "Audit Log"
        verbose_name_plural = "Audit Logs"
        ordering = ["-created_at"]
    
    def __str__(self):
        return f"{self.user} {self.get_action_display()} {self.model_name} at {self.created_at}"
    
