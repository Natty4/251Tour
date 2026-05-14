"""Request logging middleware."""
import logging
import time
import uuid

from django.utils.deprecation import MiddlewareMixin

logger = logging.getLogger("Tour251")


class RequestLoggingMiddleware(MiddlewareMixin):
    """Log all incoming requests with timing and metadata."""

    def process_request(self, request):
        request.start_time = time.time()
        request.request_id = str(uuid.uuid4())[:8]
        return None

    def process_response(self, request, response):
        duration = time.time() - getattr(request, "start_time", time.time())

        log_data = {
            "request_id": getattr(request, "request_id", "unknown"),
            "method": request.method,
            "path": request.path,
            "status_code": response.status_code,
            "duration_ms": round(duration * 1000, 2),
            "user": str(request.user) if request.user.is_authenticated else "anonymous",
            "ip": self.get_client_ip(request),
            "user_agent": request.META.get("HTTP_USER_AGENT", ""),
        }
        # Only log API requests
        if request.path.startswith('/api/'):
            if response.status_code >= 500:
                logger.error("Request failed", extra=log_data)
            elif response.status_code >= 400:
                logger.warning("Request error", extra=log_data)
            else:
                logger.info("Request completed", extra=log_data)

        # Add request ID to response headers
        response["X-Request-ID"] = getattr(request, "request_id", "unknown")
        return response

    @staticmethod
    def get_client_ip(request):
        """Extract client IP from request."""
        x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
        if x_forwarded_for:
            return x_forwarded_for.split(",")[0].strip()
        return request.META.get("REMOTE_ADDR", "")
