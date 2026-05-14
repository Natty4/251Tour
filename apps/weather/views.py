"""Weather views."""
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .services import WeatherService


@api_view(["GET"])
def current_weather(request):
    """Get current weather for coordinates.

    Query params:
    - lat: Latitude (required)
    - lon: Longitude (required)
    """
    lat = request.query_params.get("lat")
    lon = request.query_params.get("lon")

    if not lat or not lon:
        return Response(
            {"error": "Latitude and longitude are required."},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        service = WeatherService()
        weather = service.get_current_weather(float(lat), float(lon))
        return Response(weather)
    except ValueError as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response(
            {"error": "Failed to fetch weather data."},
            status=status.HTTP_503_SERVICE_UNAVAILABLE
        )

@api_view(["GET"])
def forecast_weather(request):
    """Get weather forecast for coordinates.

    Query params:
    - lat: Latitude (required)
    - lon: Longitude (required)
    - days: Number of forecast days (optional, default 3, max 5)
    - units: 'metric' or 'imperial' (optional, default 'metric')
    """
    lat = request.query_params.get("lat")
    lon = request.query_params.get("lon")
    days = request.query_params.get("days", 3)
    units = request.query_params.get("units", "metric").lower()

    if not lat or not lon:
        return Response(
            {"error": "Latitude and longitude are required."},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        lat = float(lat)
        lon = float(lon)
        days = int(days)
        if days < 1 or days > 5:
            days = 3  # Default to 3 if invalid
        if units not in ("metric", "imperial"):
            units = "metric"
    except ValueError:
        return Response(
            {"error": "Invalid parameter format."},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        service = WeatherService()
        forecast = service.get_forecast(lat, lon, days=days, units=units)
        return Response(forecast)
    except ValueError as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response(
            {"error": "Failed to fetch forecast data."},
            status=status.HTTP_503_SERVICE_UNAVAILABLE
        )
