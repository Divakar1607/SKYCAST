import json
from unittest.mock import MagicMock, patch
import pytest
from app import create_app
from config import Config
from services.openweather import _cache


@pytest.fixture
def client(tmp_path):
    Config.OPENWEATHER_API_KEY = "test-api-key"
    Config.DATA_DIR = str(tmp_path)
    Config.FAVOURITES_FILE = str(tmp_path / "favourites.json")
    Config.HISTORY_FILE = str(tmp_path / "history.json")
    _cache.clear()
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


def _mock_resp(status_code=200, payload=None):
    m = MagicMock()
    m.status_code = status_code
    m.ok = 200 <= status_code < 300
    m.json.return_value = payload or {}
    return m


def test_health_endpoint(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] == "ok"
    assert data["service"] == "SKYCAST"


def test_all_14_pages_render(client):
    routes = [
        "/", "/dashboard", "/live", "/hourly", "/forecast", "/map", "/globe",
        "/comparison", "/favourites", "/analytics", "/alerts", "/history", "/settings", "/about",
    ]
    for r in routes:
        res = client.get(r)
        assert res.status_code == 200, f"Route {r} failed with {res.status_code}"


@patch("services.openweather.requests.get")
def test_current_weather_and_recommendations(mock_get, client):
    mock_get.return_value = _mock_resp(200, {
        "name": "Chennai",
        "sys": {"country": "IN", "sunrise": 1700000000, "sunset": 1700040000},
        "coord": {"lat": 13.08, "lon": 80.27},
        "main": {"temp": 34.0, "feels_like": 38.0, "temp_min": 31.0, "temp_max": 35.0, "humidity": 70, "pressure": 1008},
        "wind": {"speed": 4.5, "deg": 120},
        "clouds": {"all": 20},
        "visibility": 10000,
        "weather": [{"main": "Clear", "description": "clear sky", "icon": "01d"}],
        "timezone": 19800,
        "dt": 1700020000,
    })
    res = client.get("/api/weather?city=Chennai")
    assert res.status_code == 200
    data = res.get_json()
    assert data["city"] == "Chennai"
    assert data["temp"] == 34.0
    assert any(r["category"] == "heat" for r in data["recommendations"])


@patch("services.openweather.requests.get")
def test_invalid_city_404(mock_get, client):
    mock_get.return_value = _mock_resp(404, {"message": "city not found"})
    res = client.get("/api/weather?city=NoSuchCityXYZ")
    assert res.status_code == 404
    assert "error" in res.get_json()


@patch("services.openweather.requests.get")
def test_invalid_api_key_401(mock_get, client):
    mock_get.return_value = _mock_resp(401, {"message": "Invalid API key"})
    res = client.get("/api/weather?city=London")
    assert res.status_code == 401


@patch("services.openweather.requests.get")
def test_forecast_and_daily_summary(mock_get, client):
    mock_get.return_value = _mock_resp(200, {
        "city": {"name": "Chennai", "country": "IN", "coord": {"lat": 13.08, "lon": 80.27}, "timezone": 19800},
        "list": [
            {
                "dt": 1700000000,
                "dt_txt": "2026-12-03 12:00:00",
                "main": {"temp": 30.0, "feels_like": 32.0, "temp_min": 29.0, "temp_max": 31.0, "humidity": 65, "pressure": 1010},
                "wind": {"speed": 3.5, "deg": 90},
                "pop": 0.2,
                "weather": [{"main": "Clouds", "description": "scattered clouds", "icon": "03d"}],
            }
        ],
    })
    res = client.get("/api/forecast?city=Chennai")
    assert res.status_code == 200
    data = res.get_json()
    assert data["city"] == "Chennai"
    assert len(data["daily"]) == 1
    assert data["daily"][0]["rain_prob"] == 20


def test_favourites_crud(client):
    res = client.post("/api/favourites", json={"city": "Chennai", "country": "IN"})
    assert res.status_code == 201
    assert len(res.get_json()["favourites"]) == 1

    res = client.get("/api/favourites")
    assert res.status_code == 200
    assert res.get_json()["favourites"][0]["city"] == "Chennai"

    res = client.delete("/api/favourites?city=Chennai")
    assert res.status_code == 200
    assert len(res.get_json()["favourites"]) == 0
