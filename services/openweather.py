import time
import requests
from typing import Any, Dict, Optional, Tuple
from config import Config


class WeatherAPIError(Exception):
    """Custom exception for OpenWeather API errors."""

    def __init__(self, message: str, status_code: int = 500):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class TTLCache:
    """Simple in-memory TTL cache to avoid redundant API requests."""

    def __init__(self, ttl_seconds: int = 300):
        self._store: Dict[str, Tuple[float, Any]] = {}
        self.ttl = ttl_seconds

    def get(self, key: str) -> Optional[Any]:
        entry = self._store.get(key)
        if not entry:
            return None
        expires_at, value = entry
        if time.time() > expires_at:
            self._store.pop(key, None)
            return None
        return value

    def set(self, key: str, value: Any) -> None:
        self._store[key] = (time.time() + self.ttl, value)

    def clear(self) -> None:
        self._store.clear()


_cache = TTLCache(ttl_seconds=Config.CACHE_TTL_SECONDS)


def _get_api_key() -> str:
    key = Config.OPENWEATHER_API_KEY
    if not key or key == "your_api_key":
        raise WeatherAPIError(
            "OpenWeather API key is not configured. Please set OPENWEATHER_API_KEY in your .env file.",
            status_code=503,
        )
    return key


def _make_request(url: str, params: Dict[str, Any]) -> Any:
    """Execute a GET request to OpenWeather with caching and comprehensive error handling."""
    api_key = _get_api_key()
    cache_key = f"{url}?{sorted(params.items())}"
    cached = _cache.get(cache_key)
    if cached is not None:
        return cached

    req_params = {**params, "appid": api_key}
    try:
        resp = requests.get(url, params=req_params, timeout=Config.REQUEST_TIMEOUT_SECONDS)
    except requests.exceptions.Timeout:
        raise WeatherAPIError("Weather service timed out. Please try again.", status_code=504)
    except requests.exceptions.ConnectionError:
        raise WeatherAPIError("Unable to connect to weather service. Check your internet connection.", status_code=503)
    except requests.exceptions.RequestException as exc:
        raise WeatherAPIError(f"Weather request failed: {str(exc)}", status_code=502)

    if resp.status_code == 401:
        raise WeatherAPIError("Invalid OpenWeather API key. Please check your configuration.", status_code=401)
    if resp.status_code == 404:
        raise WeatherAPIError("Location not found. Please check the city name and try again.", status_code=404)
    if resp.status_code == 429:
        raise WeatherAPIError("API rate limit exceeded. Please wait a moment before retrying.", status_code=429)
    if not resp.ok:
        raise WeatherAPIError(f"Weather service returned an error ({resp.status_code}).", status_code=502)

    try:
        data = resp.json()
    except ValueError:
        raise WeatherAPIError("Received invalid JSON response from weather service.", status_code=502)

    _cache.set(cache_key, data)
    return data


def normalize_current_weather(raw: Dict[str, Any]) -> Dict[str, Any]:
    """Normalize OpenWeather current weather payload into a clean, consistent schema."""
    weather_list = raw.get("weather") or [{}]
    primary = weather_list[0]
    main = raw.get("main", {})
    wind = raw.get("wind", {})
    sys_info = raw.get("sys", {})
    clouds = raw.get("clouds", {})
    coord = raw.get("coord", {})

    icon_code = primary.get("icon", "01d")
    is_night = icon_code.endswith("n")

    return {
        "city": raw.get("name", "Unknown"),
        "country": sys_info.get("country", ""),
        "coord": {"lat": coord.get("lat"), "lon": coord.get("lon")},
        "temp": main.get("temp"),
        "feels_like": main.get("feels_like"),
        "temp_min": main.get("temp_min"),
        "temp_max": main.get("temp_max"),
        "humidity": main.get("humidity"),
        "pressure": main.get("pressure"),
        "wind_speed": wind.get("speed"),
        "wind_deg": wind.get("deg"),
        "clouds": clouds.get("all"),
        "visibility": raw.get("visibility"),
        "condition": primary.get("main", "Clear"),
        "description": (primary.get("description") or "").title(),
        "icon": icon_code,
        "is_night": is_night,
        "sunrise": sys_info.get("sunrise"),
        "sunset": sys_info.get("sunset"),
        "timezone": raw.get("timezone", 0),
        "dt": raw.get("dt"),
    }


def fetch_current_weather(city: str) -> Dict[str, Any]:
    """Fetch current weather for a city name."""
    url = f"{Config.OPENWEATHER_BASE_URL}/weather"
    raw = _make_request(url, {"q": city, "units": "metric"})
    return normalize_current_weather(raw)


def fetch_weather_by_coords(lat: float, lon: float) -> Dict[str, Any]:
    """Fetch current weather by geographic coordinates."""
    url = f"{Config.OPENWEATHER_BASE_URL}/weather"
    raw = _make_request(url, {"lat": lat, "lon": lon, "units": "metric"})
    return normalize_current_weather(raw)


def fetch_forecast(city: str) -> Dict[str, Any]:
    """Fetch 5-day / 3-hour forecast for a city."""
    url = f"{Config.OPENWEATHER_BASE_URL}/forecast"
    raw = _make_request(url, {"q": city, "units": "metric"})
    city_info = raw.get("city", {})
    items = []
    for entry in raw.get("list", []):
        weather_primary = (entry.get("weather") or [{}])[0]
        main = entry.get("main", {})
        wind = entry.get("wind", {})
        items.append({
            "dt": entry.get("dt"),
            "dt_txt": entry.get("dt_txt"),
            "temp": main.get("temp"),
            "feels_like": main.get("feels_like"),
            "temp_min": main.get("temp_min"),
            "temp_max": main.get("temp_max"),
            "humidity": main.get("humidity"),
            "pressure": main.get("pressure"),
            "wind_speed": wind.get("speed"),
            "wind_deg": wind.get("deg"),
            "pop": round((entry.get("pop") or 0) * 100),
            "condition": weather_primary.get("main", "Clear"),
            "description": (weather_primary.get("description") or "").title(),
            "icon": weather_primary.get("icon", "01d"),
        })

    return {
        "city": city_info.get("name", city),
        "country": city_info.get("country", ""),
        "coord": city_info.get("coord", {}),
        "timezone": city_info.get("timezone", 0),
        "sunrise": city_info.get("sunrise"),
        "sunset": city_info.get("sunset"),
        "items": items,
    }
