from typing import Any, Dict, List
from config import Config
from services.openweather import _make_request


def geocode_city(query: str, limit: int = 5) -> List[Dict[str, Any]]:
    """Resolve city names to geographic coordinates using OpenWeather Geocoding API."""
    url = f"{Config.OPENWEATHER_GEO_URL}/direct"
    raw = _make_request(url, {"q": query, "limit": limit})
    results = []
    for item in raw:
        results.append({
            "name": item.get("name", ""),
            "state": item.get("state", ""),
            "country": item.get("country", ""),
            "lat": item.get("lat"),
            "lon": item.get("lon"),
            "display_name": ", ".join(
                part for part in [item.get("name"), item.get("state"), item.get("country")] if part
            ),
        })
    return results
