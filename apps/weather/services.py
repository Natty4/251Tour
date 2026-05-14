"""Weather service with caching and logging."""
import logging
from datetime import datetime

import requests
from django.conf import settings
from django.core.cache import cache

logger = logging.getLogger("weather")


class WeatherService:
    """Service to fetch weather data from OpenWeatherMap API."""

    CURRENT_URL = "https://api.openweathermap.org/data/2.5/weather"
    FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"

    def __init__(self):
        self.api_key = getattr(settings, "OPENWEATHER_API_KEY", "")
        if not self.api_key:
            logger.warning("OpenWeather API key not configured")

    def get_current_weather(self, lat, lon):
        """Fetch current weather for coordinates."""
        if not self.api_key:
            raise ValueError("Weather API key not configured")
        if not lat or not lon:
            raise ValueError("Latitude and longitude required")

        cache_key = f"weather:current:{lat}:{lon}"
        cached = cache.get(cache_key)
        if cached:
            return cached

        try:
            params = {"lat": lat, "lon": lon, "appid": self.api_key, "units": "metric"}
            response = requests.get(self.CURRENT_URL, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            weather = {
                "temperature": data["main"]["temp"],
                "feels_like": data["main"]["feels_like"],
                "humidity": data["main"]["humidity"],
                "pressure": data["main"]["pressure"],
                "description": data["weather"][0]["description"],
                "main": data["weather"][0]["main"],
                "icon": data["weather"][0]["icon"],
                "wind_speed": data["wind"]["speed"],
                "visibility": data.get("visibility", 0),
                "timestamp": datetime.now().isoformat(),
                "cached": False,
            }

            timeout = getattr(settings, "WEATHER_CACHE_TIMEOUT", 600)
            cache.set(cache_key, weather, timeout)
            return weather

        except requests.RequestException as e:
            logger.error(f"Weather API request failed: {str(e)}", extra={"lat": lat, "lon": lon})
            raise
        except (KeyError, IndexError) as e:
            logger.error(f"Weather API response parsing failed: {str(e)}")
            raise ValueError("Invalid weather API response")
        
        
    def get_forecast(self, lat, lon, days=3, units="metric"):
        """Fetch simplified daily weather forecast with units."""
        if not self.api_key:
            raise ValueError("Weather API key not configured")
        if not lat or not lon:
            raise ValueError("Latitude and longitude required")

        cache_key = f"weather:forecast:{lat}:{lon}:{days}:{units}"
        cached = cache.get(cache_key)
        if cached:
            return cached

        try:
            params = {"lat": lat, "lon": lon, "appid": self.api_key, "units": units}
            response = requests.get(self.FORECAST_URL, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            # Transform 3-hour forecast to daily forecast
            daily_forecast = {}
            for entry in data.get("list", []):
                dt_txt = entry["dt_txt"]  # e.g., "2026-05-13 12:00:00"
                date_str = dt_txt.split(" ")[0]  # just the date
                if date_str not in daily_forecast:
                    daily_forecast[date_str] = {
                        "temp_min": entry["main"]["temp_min"],
                        "temp_max": entry["main"]["temp_max"],
                        "weather": entry["weather"][0]["description"],
                        "icon": entry["weather"][0]["icon"],
                        "humidity": entry["main"]["humidity"],
                        "wind_speed": entry["wind"]["speed"],
                    }
                else:
                    # Update min/max temps
                    daily_forecast[date_str]["temp_min"] = min(
                        daily_forecast[date_str]["temp_min"], entry["main"]["temp_min"]
                    )
                    daily_forecast[date_str]["temp_max"] = max(
                        daily_forecast[date_str]["temp_max"], entry["main"]["temp_max"]
                    )

            # Sort dates and take only requested number of days
            sorted_dates = sorted(daily_forecast.keys())
            forecast_list = []
            for date in sorted_dates[:days]:
                forecast_list.append({"date": date, **daily_forecast[date]})

            cache_timeout = getattr(settings, "WEATHER_CACHE_TIMEOUT", 600)
            cache.set(cache_key, forecast_list, cache_timeout)
            return forecast_list

        except requests.RequestException as e:
            logger.error(f"Forecast API request failed: {str(e)}", extra={"lat": lat, "lon": lon})
            raise
        except (KeyError, IndexError) as e:
            logger.error(f"Forecast API parsing failed: {str(e)}")
            raise ValueError("Invalid forecast API response")
