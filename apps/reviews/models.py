"""Review model with Generic Foreign Key support."""
import uuid
from decimal import Decimal
from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.conf import settings
from apps.core.models import UUIDModel, BaseEntity


class Review(BaseEntity):
    """Unified review model that works with any content type."""
    
    class ReviewStatus(models.TextChoices):
        PENDING = "pending", "Pending Review"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        FLAGGED = "flagged", "Flagged for Review"
        SPAM = "spam", "Spam"

    class VisitType(models.TextChoices):
        SOLO = "solo", "Solo"
        COUPLE = "couple", "Couple"
        FAMILY = "family", "Family"
        FRIENDS = "friends", "Friends"
        BUSINESS = "business", "Business"
        GROUP = "group", "Group Tour"
    
    # User who wrote the review
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reviews"
    )
    
    # Generic Foreign Key to support any content type
    content_type = models.ForeignKey(
        ContentType,
        on_delete=models.CASCADE,
        related_name="review_content"
    )
    object_id = models.UUIDField(
        help_text="UUID of the reviewed object"
    )
    content_object = GenericForeignKey('content_type', 'object_id')
    
    # Rating (1-5)
    rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal("1.0")),
            MaxValueValidator(Decimal("5.0"))
        ],
        db_index=True,
        help_text="Overall rating from 1.0 to 5.0"
    )
    
    # Review content
    title = models.CharField(
        max_length=200,
        blank=True,
        help_text="Review title/summary"
    )
    body = models.TextField(
        help_text="Detailed review content"
    )
    
    # Visit/usage information
    visit_type = models.CharField(
        max_length=20,
        choices=VisitType.choices,
        blank=True,
        help_text="Type of visit/usage"
    )
    visit_date = models.DateField(
        null=True,
        blank=True,
        help_text="Date of visit/usage"
    )
    
    # Verification
    status = models.CharField(
        max_length=20,
        choices=ReviewStatus.choices,
        default=ReviewStatus.PENDING,
        db_index=True
    )
    is_verified_visit = models.BooleanField(
        default=False,
        help_text="Verified as actual visitor/user"
    )
    is_featured = models.BooleanField(
        default=False,
        help_text="Featured review"
    )
    
    # Engagement metrics
    helpful_count = models.PositiveIntegerField(
        default=0,
        help_text="Number of users who found this helpful"
    )
    not_helpful_count = models.PositiveIntegerField(
        default=0,
        help_text="Number of users who found this not helpful"
    )
    report_count = models.PositiveIntegerField(
        default=0,
        help_text="Number of times reported"
    )
    
    # Sub-ratings (stored as JSON for flexibility)
    sub_ratings = models.JSONField(
        default=dict,
        blank=True,
        help_text="Category-specific sub-ratings (e.g., cleanliness, service, etc.)"
    )
    
    # Media
    images = models.JSONField(
        default=list,
        blank=True,
        help_text="List of review image URLs"
    )
    
    # Moderation
    moderated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="moderated_reviews"
    )
    moderated_at = models.DateTimeField(null=True, blank=True)
    moderation_notes = models.TextField(blank=True)
    
    # Admin response
    admin_response = models.TextField(
        blank=True,
        help_text="Response from business/admin"
    )
    admin_response_at = models.DateTimeField(null=True, blank=True)
    admin_response_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="review_responses"
    )
    
    # Metadata
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    
    class Meta:
        db_table = "reviews"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["content_type", "object_id"]),
            models.Index(fields=["user", "content_type", "object_id"]),
            models.Index(fields=["status", "created_at"]),
            models.Index(fields=["rating"]),
            models.Index(fields=["is_featured", "status"]),
            models.Index(fields=["created_at"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "content_type", "object_id"],
                name="unique_review_per_user_per_object",
                condition=models.Q(is_deleted=False)
            )
        ]
        verbose_name = "Review"
        verbose_name_plural = "Reviews"
    
    def __str__(self):
        return f"Review by {self.user.email} - {self.rating}⭐ ({self.get_status_display()})"
    
    def approve(self, moderator=None):
        """Approve the review."""
        self.status = self.ReviewStatus.APPROVED
        if moderator:
            self.moderated_by = moderator
        self.moderated_at = timezone.now()
        self.save()
    
    def reject(self, moderator=None, notes=""):
        """Reject the review."""
        self.status = self.ReviewStatus.REJECTED
        if moderator:
            self.moderated_by = moderator
        self.moderated_at = timezone.now()
        if notes:
            self.moderation_notes = notes
        self.save()
    
    def flag_for_review(self):
        """Flag for moderator attention."""
        self.status = self.ReviewStatus.FLAGGED
        self.save(update_fields=['status'])
    
    @property
    def is_approved(self):
        return self.status == self.ReviewStatus.APPROVED
    
    @property
    def average_sub_rating(self):
        """Calculate average of all sub-ratings."""
        if not self.sub_ratings:
            return None
        values = [v for v in self.sub_ratings.values() if v is not None]
        if not values:
            return None
        return sum(values) / len(values)


class ReviewHelpful(UUIDModel):
    """Track user helpful votes on reviews."""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )
    review = models.ForeignKey(
        Review,
        on_delete=models.CASCADE,
        related_name="helpful_votes"
    )
    is_helpful = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = "review_helpful_votes"
        unique_together = ["user", "review"]
        indexes = [
            models.Index(fields=["review", "is_helpful"]),
        ]
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Update review helpful counts
        if self.is_helpful:
            Review.objects.filter(pk=self.review_id).update(
                helpful_count=models.F('helpful_count') + 1
            )
        else:
            Review.objects.filter(pk=self.review_id).update(
                not_helpful_count=models.F('not_helpful_count') + 1
            )


class ReviewReport(UUIDModel):
    """User reports on inappropriate reviews."""
    review = models.ForeignKey(
        Review,
        on_delete=models.CASCADE,
        related_name="reports"
    )
    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )
    reason = models.CharField(max_length=100)
    details = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    resolved = models.BooleanField(default=False)
    resolved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="resolved_reports"
    )
    resolved_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = "review_reports"
        unique_together = ["review", "reporter"]