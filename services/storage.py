import json
import os
from datetime import datetime, timezone
from typing import Any, Dict, List
from config import Config


def _ensure_data_dir() -> None:
    os.makedirs(Config.DATA_DIR, exist_ok=True)


def _read_json(path: str, default: Any) -> Any:
    _ensure_data_dir()
    if not os.path.exists(path):
        return default
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (ValueError, OSError):
        return default


def _write_json(path: str, data: Any) -> None:
    _ensure_data_dir()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def get_favourites() -> List[Dict[str, Any]]:
    return _read_json(Config.FAVOURITES_FILE, [])


def add_favourite(city: str, country: str = "", lat: float = None, lon: float = None) -> List[Dict[str, Any]]:
    favs = get_favourites()
    normalized = city.strip().lower()
    if not any(f.get("city", "").lower() == normalized for f in favs):
        favs.append({
            "city": city.strip(),
            "country": country.strip(),
            "lat": lat,
            "lon": lon,
            "added_at": datetime.now(timezone.utc).isoformat(),
        })
        _write_json(Config.FAVOURITES_FILE, favs)
    return favs


def remove_favourite(city: str) -> List[Dict[str, Any]]:
    favs = get_favourites()
    normalized = city.strip().lower()
    updated = [f for f in favs if f.get("city", "").lower() != normalized]
    _write_json(Config.FAVOURITES_FILE, updated)
    return updated


def get_history() -> List[Dict[str, Any]]:
    return _read_json(Config.HISTORY_FILE, [])


def record_history(city: str, country: str = "") -> List[Dict[str, Any]]:
    history = get_history()
    normalized = city.strip().lower()
    now = datetime.now(timezone.utc).isoformat()
    existing = next((h for h in history if h.get("city", "").lower() == normalized), None)
    if existing:
        existing["count"] = existing.get("count", 1) + 1
        existing["last_searched"] = now
        if country:
            existing["country"] = country
        history.remove(existing)
        history.insert(0, existing)
    else:
        history.insert(0, {
            "city": city.strip(),
            "country": country.strip(),
            "count": 1,
            "last_searched": now,
        })
    history = history[:50]
    _write_json(Config.HISTORY_FILE, history)
    return history
