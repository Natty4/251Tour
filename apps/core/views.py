"""Core views."""
from rest_framework.decorators import api_view
from rest_framework.response import Response


@api_view(["GET"])
def health_check(request):
    """API health check endpoint."""
    return Response({
        "status": "healthy",
        "service": "Tour251 API",
        "version": "1.0.0"
    })
