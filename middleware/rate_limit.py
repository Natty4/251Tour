"""Rate limiting middleware using django-ratelimit."""
import logging

from django.http import JsonResponse
from django_ratelimit.core import is_ratelimited
from django_ratelimit.exceptions import Ratelimited

logger = logging.getLogger("Tour251")


class RateLimitMiddleware:
    """Apply rate limiting to API endpoints."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Skip rate limiting for admin and static/media
        if request.path.startswith(("/admin/", "/static/", "/media/")):
            return self.get_response(request)

        # Apply different limits for API vs regular requests
        if request.path.startswith("/api/"):
            # API rate limiting handled by DRF throttling
            pass
        else:
            # General rate limiting for non-API requests
            if is_ratelimited(
                request,
                group="general",
                key="ip",
                rate="200/m",
                method=is_ratelimited.ALL,
                increment=True
            ):
                logger.warning(f"Rate limit exceeded for IP: {request.META.get('REMOTE_ADDR')}")
                return JsonResponse(
                    {"error": "Rate limit exceeded. Please try again later."},
                    status=429
                )

        return self.get_response(request)
