from collections import defaultdict
from typing import Any, Dict, List


def summarize_daily_forecast(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Aggregate 3-hour forecast intervals into daily summaries."""
    days: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for item in items:
        dt_txt = item.get("dt_txt", "")
        date_key = dt_txt.split(" ")[0] if dt_txt else "unknown"
        days[date_key].append(item)

    summaries = []
    for date_key, entries in list(days.items())[:5]:
        temps = [e["temp"] for e in entries if e.get("temp") is not None]
        humidities = [e["humidity"] for e in entries if e.get("humidity") is not None]
        winds = [e["wind_speed"] for e in entries if e.get("wind_speed") is not None]
        pops = [e["pop"] for e in entries if e.get("pop") is not None]
        mid_entry = entries[len(entries) // 2]
        summaries.append({
            "date": date_key,
            "temp_avg": round(sum(temps) / len(temps), 1) if temps else None,
            "temp_min": round(min(temps), 1) if temps else None,
            "temp_max": round(max(temps), 1) if temps else None,
            "humidity_avg": round(sum(humidities) / len(humidities)) if humidities else None,
            "wind_avg": round(sum(winds) / len(winds), 1) if winds else None,
            "rain_prob": max(pops) if pops else 0,
            "condition": mid_entry.get("condition", "Clear"),
            "description": mid_entry.get("description", ""),
            "icon": mid_entry.get("icon", "01d"),
        })
    return summaries
