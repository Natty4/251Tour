"""Transport provider models."""
from decimal import Decimal
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from apps.core.models import BaseEntity


class TransportProvider(BaseEntity):
    """Transport provider model."""

    class ProviderType(models.TextChoices):
        TAXI = "taxi", "Taxi"
        RIDE_SHARE = "ride_share", "Ride Share"
        BUS = "bus", "Bus"
        TRAIN = "train", "Train"
        METRO = "metro", "Metro"
        FERRY = "ferry", "Ferry"
        BIKE = "bike", "Bike Rental"
        SCOOTER = "scooter", "E-Scooter"
        CAR_RENTAL = "car_rental", "Car Rental"
        SHUTTLE = "shuttle", "Shuttle"

    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    provider_type = models.CharField(max_length=20, choices=ProviderType.choices)
    description = models.TextField(blank=True)

    # Contact
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    website = models.URLField(blank=True)
    booking_url = models.URLField(blank=True)

    # Coverage
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=100)

    # Pricing
    price_estimate = models.CharField(max_length=50, blank=True, help_text="e.g., $15-25")
    currency = models.CharField(max_length=3, default="USD")

    # Rating
    rating = models.DecimalField(
        max_digits=3, decimal_places=2, 
        validators=[
            MinValueValidator(Decimal("0")),
            MaxValueValidator(Decimal("5"))
        ],
        default=Decimal("0")
    )
    review_count = models.PositiveIntegerField(default=0)

    # Status
    is_active = models.BooleanField(default=True)

    # Media
    logo = models.ImageField(upload_to="transport/logos/", blank=True, null=True)

    # Relations
    attractions = models.ManyToManyField(
        "attractions.Attraction",
        related_name="transport_providers",
        blank=True
    )

    class Meta:
        ordering = ["-rating", "name"]
        verbose_name = "Transport Provider"
        verbose_name_plural = "Transport Providers"
        indexes = [
            models.Index(fields=["provider_type", "is_active"]),
            models.Index(fields=["city", "is_active"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.get_provider_type_display()})"

