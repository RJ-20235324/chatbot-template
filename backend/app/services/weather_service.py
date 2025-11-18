import logging
from typing import Dict, Optional, Any
import aiohttp
import os
from datetime import datetime

logger = logging.getLogger(__name__)


class WeatherService:
    """
    Real-time weather data from official sources
    Uses the configured WEATHERAPI_KEY (WeatherAPI.com) as the primary source.
    """

    def __init__(self):
        # Determine which API to use and read the correct key
        self.weather_api_type = os.getenv("WEATHER_API_TYPE", "weatherapi")
        self.api_key = os.getenv("WEATHERAPI_KEY", "")  # Read the key from .env
        self.base_url = "http://api.weatherapi.com/v1"

        if not self.api_key:
            logger.warning("WEATHERAPI_KEY not found in environment. Weather API calls will fail.")

        self.pagasa_url = "https://www.pagasa.dost.gov.ph"  # Philippine weather service
        self.timeout = aiohttp.ClientTimeout(total=10)

    async def get_weather(self, location: str) -> Dict:
        """
        Get real-time weather data for a location
        """
        try:
            # Try primary source (WeatherAPI.com)
            weather_data = await self._get_weatherapi(location, "current.json")
            if weather_data:
                return weather_data

            # Try PAGASA (Philippine official weather service)
            # NOTE: PAGASA is complex to scrape, this is a placeholder URL that might not work directly.
            weather_data = await self._get_pagasa_weather(location)
            if weather_data and "error" not in weather_data:
                return weather_data

            # Fallback
            return self._get_default_weather(location)

        except Exception as e:
            logger.error(f"Weather service error: {str(e)}")
            return self._get_default_weather(location)

    async def _get_weatherapi(self, location: str, endpoint: str) -> Optional[Dict]:
        """Get weather from WeatherAPI.com (current or forecast)"""
        try:
            if not self.api_key:
                return None

            url = f"{self.base_url}/{endpoint}"

            params = {
                "key": self.api_key,
                "q": location,
                # Set a default forecast length for the forecast endpoint
                "days": 7 if endpoint == "forecast.json" else 1
            }

            async with aiohttp.ClientSession(timeout=self.timeout) as session:
                async with session.get(url, params=params) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        if endpoint == "current.json":
                            return self._format_weatherapi_current(data, location)
                        elif endpoint == "forecast.json":
                            return self._format_weatherapi_forecast(data, location)
                    elif resp.status == 400:
                        logger.warning(f"WeatherAPI 400 error for location '{location}': {await resp.text()}")
            return None
        except Exception as e:
            logger.warning(f"WeatherAPI error: {str(e)}")
            return None

    # Placeholder for PAGASA - logic remains unchanged from original
    async def _get_pagasa_weather(self, location: str) -> Optional[Dict]:
        """Get weather from PAGASA (Philippine official weather service)"""
        try:
            url = f"{self.pagasa_url}/api/weather"

            params = {
                "location": location,
                "format": "json"
            }

            async with aiohttp.ClientSession(timeout=self.timeout) as session:
                async with session.get(url, params=params) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        # Assuming a simple formatter for PAGASA data
                        return self._format_pagasa(data, location)

            return None
        except Exception as e:
            logger.warning(f"PAGASA error: {str(e)}")
            return None

    def _format_weatherapi_current(self, data: Dict[str, Any], location: str) -> Dict:
        """Format WeatherAPI current response"""
        current = data.get("current", {})
        location_data = data.get("location", {})

        return {
            "location": location_data.get("name", location),
            "region": location_data.get("region"),
            "temperature": current.get("temp_c"),
            "feels_like": current.get("feelslike_c"),
            "humidity": current.get("humidity"),
            "pressure": current.get("pressure_mb"),
            "condition": current.get("condition", {}).get("text"),
            "wind_speed": current.get("wind_kph"),
            "wind_direction": current.get("wind_dir"),
            "rainfall": current.get("precip_mm"),
            "uv_index": current.get("uv"),
            "is_day": current.get("is_day") == 1,
            "source_url": "https://www.weatherapi.com/",
            "source_title": "WeatherAPI.com - Real-time Weather Data",
            "last_updated": location_data.get("localtime", datetime.now().isoformat()),
            "sources": [
                {
                    "title": "WeatherAPI.com",
                    "url": "https://www.weatherapi.com/",
                    "type": "weather"
                }
            ]
        }

    def _format_pagasa(self, data: Dict, location: str) -> Dict:
        """
        Format PAGASA response
        (Note: This formatter is based on an assumed PAGASA API structure and may need adjustments)
        """
        return {
            "location": location,
            "temperature": data.get("temperature"),
            "humidity": data.get("humidity"),
            "condition": data.get("weather_condition"),
            "wind_speed": data.get("wind_speed"),
            "rainfall": data.get("rainfall_mm"),
            "uv_index": data.get("uv_index"),
            "source_url": "https://www.pagasa.dost.gov.ph",
            "source_title": "PAGASA - Philippine Weather Service",
            "last_updated": data.get("timestamp", datetime.now().isoformat()),
            "sources": [
                {
                    "title": "PAGASA - Weather Forecast",
                    "url": "https://www.pagasa.dost.gov.ph",
                    "type": "official"
                }
            ]
        }

    def _get_default_weather(self, location: str) -> Dict:
        """Default weather when APIs are unavailable"""
        return {
            "location": location,
            "temperature": 28.0,
            "humidity": 75,
            "condition": "Partly Cloudy",
            "wind_speed": 5.2,
            "rainfall": 0,
            "note": "Default values - real-time data unavailable",
            "source_url": "https://www.pagasa.dost.gov.ph",
            "source_title": "PAGASA - Philippine Weather Service",
            "last_updated": datetime.now().isoformat(),
            "sources": [
                {
                    "title": "PAGASA Weather Service",
                    "url": "https://www.pagasa.dost.gov.ph",
                    "type": "official"
                }
            ]
        }

    async def get_forecast(self, location: str, days: int = 7) -> Dict:
        """Get weather forecast for specified days using WeatherAPI.com"""
        try:
            if self.api_key:
                # Use the dedicated internal WeatherAPI getter for forecast
                weather_data = await self._get_weatherapi(location, "forecast.json")
                if weather_data:
                    return weather_data
        except Exception as e:
            logger.warning(f"Forecast error: {str(e)}")

        return {"error": "Forecast unavailable"}

    def _format_weatherapi_forecast(self, data: Dict[str, Any], location: str) -> Dict:
        """Format WeatherAPI forecast response"""
        location_data = data.get("location", {})
        forecast_days = data.get("forecast", {}).get("forecastday", [])

        forecasts = []
        for day in forecast_days:
            date = day.get("date")
            astro = day.get("astro", {})
            day_data = day.get("day", {})

            forecasts.append({
                "date": date,
                "max_temp": day_data.get("maxtemp_c"),
                "min_temp": day_data.get("mintemp_c"),
                "avg_temp": day_data.get("avgtemp_c"),
                "condition": day_data.get("condition", {}).get("text"),
                "total_rainfall_mm": day_data.get("totalprecip_mm"),
                "avg_humidity": day_data.get("avghumidity"),
                "sunrise": astro.get("sunrise"),
                "sunset": astro.get("sunset")
            })

        return {
            "location": location_data.get("name", location),
            "forecast": forecasts,
            "source_url": "https://www.weatherapi.com/",
            "source_title": "WeatherAPI.com Forecast",
            "last_updated": datetime.now().isoformat(),
            "sources": [
                {
                    "title": "WeatherAPI.com Forecast",
                    "url": "https://www.weatherapi.com/",
                    "type": "weather"
                }
            ]
        }


# Initialize service
weather_service = WeatherService()