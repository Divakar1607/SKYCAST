from typing import Any, Dict, List


def generate_recommendations(weather: Dict[str, Any]) -> List[Dict[str, str]]:
    """Generate practical, general weather-based suggestions from live weather data."""
    tips: List[Dict[str, str]] = []
    temp = weather.get("temp")
    condition = (weather.get("condition") or "").lower()
    wind = weather.get("wind_speed") or 0
    humidity = weather.get("humidity") or 0

    if "rain" in condition or "drizzle" in condition or "thunderstorm" in condition:
        tips.append({
            "title": "Carry an Umbrella",
            "detail": "Rainy conditions detected. Keep an umbrella or waterproof jacket handy.",
            "category": "rain",
        })
    if "snow" in condition:
        tips.append({
            "title": "Winter Gear Advised",
            "detail": "Snowfall is present. Wear insulated layers and non-slip footwear.",
            "category": "snow",
        })
    if temp is not None and temp >= 32:
        tips.append({
            "title": "Stay Hydrated",
            "detail": "High temperatures recorded. Drink plenty of water and limit direct sun exposure.",
            "category": "heat",
        })
    elif temp is not None and temp <= 12:
        tips.append({
            "title": "Dress Warmly",
            "detail": "Cool temperatures outside. Consider wearing a warm coat or layered clothing.",
            "category": "cold",
        })
    if wind >= 10:
        tips.append({
            "title": "Windy Conditions",
            "detail": "Stronger winds expected. Secure loose outdoor items and plan travel accordingly.",
            "category": "wind",
        })
    if humidity >= 80 and "rain" not in condition:
        tips.append({
            "title": "High Humidity",
            "detail": "Air feels muggy. Breathable fabrics will help keep you comfortable.",
            "category": "humidity",
        })

    if not tips:
        tips.append({
            "title": "Pleasant Conditions",
            "detail": "Weather looks comfortable for outdoor activities. Enjoy your day!",
            "category": "clear",
        })

    return tips
