import time
from collections import defaultdict
from flask import Blueprint, jsonify, request
from config import Config
from services.openweather import (
    WeatherAPIError,
    fetch_current_weather,
    fetch_forecast,
    fetch_weather_by_coords,
)
from services.geocoding import geocode_city
from services.analytics import summarize_daily_forecast
from services.recommendations import generate_recommendations
from services.storage import (
    add_favourite,
    get_favourites,
    get_history,
    record_history,
    remove_favourite,
)

weather_bp = Blueprint("weather", __name__, url_prefix="/api")

_rate_buckets = defaultdict(list)


def _is_rate_limited(client_ip: str) -> bool:
    now = time.time()
    window_start = now - 60
    bucket = [ts for ts in _rate_buckets[client_ip] if ts > window_start]
    _rate_buckets[client_ip] = bucket
    if len(bucket) >= Config.RATE_LIMIT_PER_MINUTE:
        return True
    bucket.append(now)
    return False


@weather_bp.before_request
def check_rate_limit():
    if request.endpoint == "weather.health":
        return None
    ip = request.remote_addr or "unknown"
    if _is_rate_limited(ip):
        return jsonify({"error": "Too many requests. Please slow down."}), 429
    return None


@weather_bp.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "service": "SKYCAST",
        "api_configured": bool(Config.OPENWEATHER_API_KEY and Config.OPENWEATHER_API_KEY != "your_api_key"),
    })


@weather_bp.route("/weather", methods=["GET"])
def get_weather():
    city = (request.args.get("city") or "").strip()
    if not city:
        return jsonify({"error": "Query parameter 'city' is required."}), 400
    try:
        data = fetch_current_weather(city)
        record_history(data["city"], data.get("country", ""))
        data["recommendations"] = generate_recommendations(data)
        return jsonify(data)
    except WeatherAPIError as exc:
        return jsonify({"error": exc.message}), exc.status_code


@weather_bp.route("/weather/coordinates", methods=["GET"])
def get_weather_by_coordinates():
    lat_raw = request.args.get("lat")
    lon_raw = request.args.get("lon")
    if lat_raw is None or lon_raw is None:
        return jsonify({"error": "Query parameters 'lat' and 'lon' are required."}), 400
    try:
        lat = float(lat_raw)
        lon = float(lon_raw)
    except ValueError:
        return jsonify({"error": "Invalid coordinates. 'lat' and 'lon' must be numbers."}), 400

    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        return jsonify({"error": "Coordinates out of valid range."}), 400

    try:
        data = fetch_weather_by_coords(lat, lon)
        record_history(data["city"], data.get("country", ""))
        data["recommendations"] = generate_recommendations(data)
        return jsonify(data)
    except WeatherAPIError as exc:
        return jsonify({"error": exc.message}), exc.status_code


@weather_bp.route("/forecast", methods=["GET"])
def get_forecast():
    city = (request.args.get("city") or "").strip()
    if not city:
        return jsonify({"error": "Query parameter 'city' is required."}), 400
    try:
        forecast = fetch_forecast(city)
        forecast["daily"] = summarize_daily_forecast(forecast.get("items", []))
        return jsonify(forecast)
    except WeatherAPIError as exc:
        return jsonify({"error": exc.message}), exc.status_code


@weather_bp.route("/geocode", methods=["GET"])
def get_geocode():
    city = (request.args.get("city") or "").strip()
    if not city:
        return jsonify({"error": "Query parameter 'city' is required."}), 400
    try:
        results = geocode_city(city)
        return jsonify({"results": results})
    except WeatherAPIError as exc:
        return jsonify({"error": exc.message}), exc.status_code


@weather_bp.route("/compare", methods=["GET"])
def compare_cities():
    cities_raw = (request.args.get("cities") or "").strip()
    if not cities_raw:
        return jsonify({"error": "Query parameter 'cities' (comma-separated) is required."}), 400
    cities = [c.strip() for c in cities_raw.split(",") if c.strip()]
    if len(cities) < 2:
        return jsonify({"error": "Please provide at least two cities to compare."}), 400
    if len(cities) > 5:
        cities = cities[:5]

    results = []
    errors = []
    for city in cities:
        try:
            weather = fetch_current_weather(city)
            results.append(weather)
        except WeatherAPIError as exc:
            errors.append({"city": city, "error": exc.message})

    if not results:
        return jsonify({"error": "Unable to fetch weather for any of the specified cities.", "details": errors}), 404

    return jsonify({"cities": results, "errors": errors})


@weather_bp.route("/favourites", methods=["GET"])
def list_favourites():
    return jsonify({"favourites": get_favourites()})


@weather_bp.route("/favourites", methods=["POST"])
def create_favourite():
    payload = request.get_json(silent=True) or {}
    city = (payload.get("city") or "").strip()
    if not city:
        return jsonify({"error": "Field 'city' is required."}), 400
    favs = add_favourite(
        city=city,
        country=payload.get("country", ""),
        lat=payload.get("lat"),
        lon=payload.get("lon"),
    )
    return jsonify({"favourites": favs}), 201


@weather_bp.route("/favourites", methods=["DELETE"])
def delete_favourite():
    city = (request.args.get("city") or "").strip()
    if not city:
        payload = request.get_json(silent=True) or {}
        city = (payload.get("city") or "").strip()
    if not city:
        return jsonify({"error": "Field or query parameter 'city' is required."}), 400
    favs = remove_favourite(city)
    return jsonify({"favourites": favs})


@weather_bp.route("/history", methods=["GET"])
def list_history():
    return jsonify({"history": get_history()})
