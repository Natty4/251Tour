"""Accommodation models."""
# from django.contrib.gis.db import models as gis_models
from decimal import Decimal
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from apps.core.models import BaseEntity


class Accommodation(BaseEntity):
    """Accommodation model (hotels, hostels, etc.)."""

    class Type(models.TextChoices):
        HOTEL = "hotel", "Hotel"
        HOSTEL = "hostel", "Hostel"
        BNB = "bnb", "Bed & Breakfast"
        APARTMENT = "apartment", "Apartment"
        RESORT = "resort", "Resort"
        CAMPING = "camping", "Camping"

    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    accommodation_type = models.CharField(max_length=20, choices=Type.choices)

    # Location
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    address = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=100)

    # Media
    image = models.ImageField(upload_to="accommodations/", blank=True, null=True)
    gallery = models.JSONField(default=list, blank=True)

    # Details
    rating = models.DecimalField(
        max_digits=3, decimal_places=2, 
        validators=[
            MinValueValidator(Decimal("0")),
            MaxValueValidator(Decimal("5"))
        ],
        default=Decimal("0")
    )
    review_count = models.PositiveIntegerField(default=0)
    price_per_night = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    currency = models.CharField(max_length=3, default="USD")
    amenities = models.JSONField(default=list, blank=True, help_text="List of amenities")

    # Contact
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    website = models.URLField(blank=True)
    booking_url = models.URLField(blank=True)

    # Status
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-rating", "name"]
        verbose_name = "Accommodation"
        verbose_name_plural = "Accommodations"
        indexes = [
            models.Index(fields=["accommodation_type", "is_active"]),
            models.Index(fields=["city", "is_active"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.city})"
    
    class SimplePoint:
        def __init__(self, x, y):
            self.x = x
            self.y = y

    @property
    def location(self):
        if self.latitude is not None and self.longitude is not None:
            return self.SimplePoint(self.longitude, self.latitude)
        return None

    @location.setter
    def location(self, value):
        if value:
            self.longitude = value.x
            self.latitude = value.y
        else:
            self.latitude = None
            self.longitude = None
