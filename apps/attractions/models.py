"""Attraction models."""
from decimal import Decimal
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


# apps/attractions/models.py
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal
from apps.core.models import (
    UUIDModel, 
    TimestampModel,  
    BaseEntity
    )


class City(UUIDModel, TimestampModel):
    """City model for grouping attractions."""
    name = models.CharField(max_length=100, unique=True)
    country = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    image = models.ImageField(upload_to="cities/", blank=True, null=True)
    
    # City-specific travel info
    timezone = models.CharField(max_length=50, blank=True)
    language = models.CharField(max_length=100, blank=True)
    currency = models.CharField(max_length=50, blank=True)
    power_outlet = models.CharField(max_length=50, blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "City"
        verbose_name_plural = "Cities"

    def __str__(self):
        return f"{self.name}, {self.country}"


class Category(UUIDModel, TimestampModel):
    """Attraction category."""
    name = models.CharField(max_length=50, unique=True)
    icon = models.CharField(max_length=50, blank=True)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name = "Category"
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name


class Attraction(BaseEntity):
    """Enhanced tourist attraction model with comprehensive travel data."""

    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        INACTIVE = "inactive", "Inactive"
        FEATURED = "featured", "Featured"

    # Basic info
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    short_description = models.CharField(max_length=300, blank=True)
    
    # Relationships
    city = models.ForeignKey(
        City, on_delete=models.CASCADE, related_name="attractions"
    )
    categories = models.ManyToManyField(Category, related_name="attractions", blank=True)
    
    # Location
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    address = models.CharField(max_length=255, blank=True)

    # Media
    hero_image = models.ImageField(upload_to="attractions/hero/")
    gallery = models.JSONField(
        default=list, blank=True, help_text="List of image URLs"
    )
    video_url = models.URLField(blank=True, help_text="YouTube or Vimeo URL")
    
    # Ratings and reviews
    rating = models.DecimalField(
        max_digits=3, decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0")),
            MaxValueValidator(Decimal("5"))
        ],
        default=Decimal("0")
    )
    review_count = models.PositiveIntegerField(default=0)
    
    # Pricing
    price_range = models.CharField(
        max_length=10, blank=True, help_text="e.g., $, $$, $$$"
    )
    
    # Hours and duration
    opening_hours = models.JSONField(
        default=dict, blank=True, help_text="Opening hours by day"
    )
    duration_minutes = models.PositiveIntegerField(
        default=60, help_text="Average visit duration"
    )
    best_time_to_visit = models.TextField(blank=True)
    peak_hours = models.JSONField(default=list, blank=True)
    
    # Status and ordering
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.ACTIVE
    )
    is_featured = models.BooleanField(default=False)
    featured_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["-is_featured", "featured_order", "-rating", "name"]
        verbose_name = "Attraction"
        verbose_name_plural = "Attractions"
        indexes = [
            models.Index(fields=["status", "is_featured"]),
            models.Index(fields=["city", "status"]),
            models.Index(fields=["slug"]),
            models.Index(fields=["latitude", "longitude"]),
        ]

    def __str__(self):
        return self.name
    
    @property
    def location(self):
        """Return location tuple without GeoDjango."""
        if self.latitude is not None and self.longitude is not None:
            return (self.latitude, self.longitude)
        return None


class SafetyAndHealth(UUIDModel, TimestampModel):
    """Safety and health information for an attraction."""
    
    class RiskLevel(models.TextChoices):
        LOW = "low", "Low Risk"
        MODERATE = "moderate", "Moderate Risk"
        HIGH = "high", "High Risk"
        EXTREME = "extreme", "Extreme Risk - Caution Advised"
    
    attraction = models.OneToOneField(
        Attraction,
        on_delete=models.CASCADE,
        related_name="safety_health"
    )
    
    safety_rating = models.CharField(
        max_length=20,
        choices=RiskLevel.choices,
        default=RiskLevel.LOW
    )
    safety_description = models.TextField(blank=True)
    emergency_contacts = models.JSONField(
        default=dict,
        help_text="Local emergency numbers (police, ambulance, etc.)",
        blank=True
    )
    nearest_hospital = models.CharField(max_length=255, blank=True)
    nearest_police = models.CharField(max_length=255, blank=True)
    
    vaccination_required = models.JSONField(
        default=list,
        blank=True,
        help_text="Required or recommended vaccinations"
    )
    health_advisory = models.TextField(blank=True)
    altitude_meters = models.PositiveIntegerField(null=True, blank=True)
    air_quality_index = models.PositiveIntegerField(null=True, blank=True)
    
    wheelchair_accessible = models.BooleanField(default=False)
    accessibility_features = models.JSONField(
        default=list,
        blank=True,
        help_text="List of accessibility features"
    )
    
    covid_guidelines = models.TextField(blank=True)
    mask_required = models.BooleanField(default=False)
    social_distancing = models.BooleanField(default=False)
    capacity_limit = models.PositiveIntegerField(null=True, blank=True)
    
    class Meta:
        db_table = "attraction_safety_health"
        verbose_name = "Safety & Health Info"
        verbose_name_plural = "Safety & Health Info"
    
    def __str__(self):
        return f"Safety Info - {self.attraction.name if hasattr(self, 'attraction') else 'Unlinked'}"


class CultureAndEtiquette(UUIDModel, TimestampModel):
    """Cultural information and etiquette guidelines."""
    
    attraction = models.OneToOneField(
        Attraction,
        on_delete=models.CASCADE,
        related_name="culture_etiquette"
    )
    
    cultural_significance = models.TextField(blank=True)
    historical_background = models.TextField(blank=True)
    local_customs = models.JSONField(
        default=list,
        blank=True,
        help_text="Important local customs to be aware of"
    )
    
    dress_code = models.TextField(blank=True)
    dress_code_strictness = models.CharField(
        max_length=20,
        choices=[
            ("none", "No Dress Code"),
            ("casual", "Casual"),
            ("smart_casual", "Smart Casual"),
            ("formal", "Formal"),
            ("religious", "Religious Attire Required"),
        ],
        default="casual"
    )
    
    photography_allowed = models.BooleanField(default=True)
    photography_restrictions = models.TextField(blank=True)
    flash_photography = models.BooleanField(default=True)
    tripod_allowed = models.BooleanField(default=False)
    
    tipping_custom = models.TextField(blank=True)
    greeting_custom = models.TextField(blank=True)
    language_tips = models.JSONField(
        default=list,
        blank=True,
        help_text="Useful local phrases"
    )
    
    religious_sensitivity = models.TextField(blank=True)
    sacred_sites_info = models.TextField(blank=True)
    
    dining_etiquette = models.TextField(blank=True)
    bargaining_accepted = models.BooleanField(default=False)
    bargaining_tips = models.TextField(blank=True)
    
    class Meta:
        db_table = "attraction_culture_etiquette"
        verbose_name = "Culture & Etiquette Info"
        verbose_name_plural = "Culture & Etiquette Info"
    
    def __str__(self):
        return f"Culture Info - {self.attraction.name if hasattr(self, 'attraction') else 'Unlinked'}"


class HealthGuide(UUIDModel, TimestampModel):
    """Health and medical guide for travelers."""
    
    attraction = models.OneToOneField(
        Attraction,
        on_delete=models.CASCADE,
        related_name="health_guide"
    )
    
    nearest_hospital = models.CharField(max_length=255, blank=True)
    hospital_distance_km = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True
    )
    nearest_pharmacy = models.CharField(max_length=255, blank=True)
    pharmacy_distance_km = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True
    )
    
    altitude_sickness_risk = models.BooleanField(default=False)
    altitude_warning = models.TextField(blank=True)
    mosquito_borne_diseases = models.BooleanField(default=False)
    mosquito_prevention = models.TextField(blank=True)
    
    tap_water_safe = models.BooleanField(default=True)
    water_advisory = models.TextField(blank=True)
    food_safety_tips = models.TextField(blank=True)
    
    travel_insurance_recommended = models.BooleanField(default=True)
    insurance_tips = models.TextField(blank=True)
    
    emergency_phrases = models.JSONField(
        default=dict,
        blank=True,
        help_text="Key emergency phrases in local language"
    )
    
    sun_protection_needed = models.BooleanField(default=True)
    heat_stroke_risk = models.BooleanField(default=False)
    cold_exposure_risk = models.BooleanField(default=False)
    
    class Meta:
        db_table = "attraction_health_guide"
        verbose_name = "Health Guide"
        verbose_name_plural = "Health Guides"
    
    def __str__(self):
        return f"Health Guide - {self.attraction.name if hasattr(self, 'attraction') else 'Unlinked'}"


class EntryRequirement(UUIDModel, TimestampModel):
    """Entry requirements and visitor information."""
    
    attraction = models.OneToOneField(
        Attraction,
        on_delete=models.CASCADE,
        related_name="entry_requirements"
    )
    
    has_entry_fee = models.BooleanField(default=True)
    adult_price = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    child_price = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    senior_price = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    student_price = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    family_price = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    currency = models.CharField(max_length=3, default="USD")
    
    free_admission_days = models.JSONField(
        default=list,
        blank=True,
        help_text="Days/times with free admission"
    )
    
    advance_booking_required = models.BooleanField(default=False)
    booking_url = models.URLField(blank=True)
    ticket_validity = models.CharField(
        max_length=100,
        blank=True,
        help_text="How long tickets are valid"
    )
    
    passport_required = models.BooleanField(default=False)
    id_required = models.BooleanField(default=False)
    visa_required = models.BooleanField(default=False)
    
    minimum_age = models.PositiveIntegerField(null=True, blank=True)
    maximum_age = models.PositiveIntegerField(null=True, blank=True)
    children_allowed = models.BooleanField(default=True)
    
    group_discounts = models.BooleanField(default=False)
    max_group_size = models.PositiveIntegerField(null=True, blank=True)
    guided_tour_available = models.BooleanField(default=False)
    
    disability_discount = models.BooleanField(default=False)
    companion_free = models.BooleanField(default=False)
    
    class Meta:
        db_table = "attraction_entry_requirements"
        verbose_name = "Entry Requirement"
        verbose_name_plural = "Entry Requirements"
    
    def __str__(self):
        return f"Entry Requirements - {self.attraction.name if hasattr(self, 'attraction') else 'Unlinked'}"