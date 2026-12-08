from typing import Any, Dict, List
import httpx

from app.services.up_data import UP_DISTRICTS


WMO_WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Light snow",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
    96: "Thunderstorm with hail",
    99: "Severe thunderstorm with hail",
}


def _generate_alerts_and_precautions(
    temp_c: float,
    humidity: float,
    wind_kmh: float,
    daily: List[Dict[str, Any]],
) -> tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    alerts: List[Dict[str, str]] = []
    precautions: List[Dict[str, str]] = []

    max_rain_next_3d = max((d.get("rain_mm", 0.0) for d in daily[:3]), default=0.0)
    max_temp_next_3d = max((d.get("temp_max", temp_c) for d in daily[:3]), default=temp_c)

    if max_rain_next_3d >= 30.0:
        alerts.append({
            "type": "heavy_rain",
            "severity": "high",
            "title": "Heavy Rainfall Alert",
            "message": f"Up to {max_rain_next_3d:.1f} mm rainfall forecast in the next 3 days. Clear field drainage channels immediately.",
        })
        precautions.append({
            "crop": "Tomato & Chilli",
            "advice": "Ensure raised beds and drainage outlets are open to prevent root rot and bacterial wilt; pause irrigation and foliar sprays.",
        })
        precautions.append({
            "crop": "Potato",
            "advice": "High moisture increases Late Blight risk. Avoid waterlogging in ridges and inspect lower leaves after rain.",
        })
    elif max_rain_next_3d >= 10.0:
        alerts.append({
            "type": "rain_watch",
            "severity": "medium",
            "title": "Moderate Rainfall Expected",
            "message": f"Rain around {max_rain_next_3d:.1f} mm expected. Delay pesticide spraying and skip scheduled irrigation.",
        })

    if max_temp_next_3d >= 40.0 or temp_c >= 40.0:
        alerts.append({
            "type": "heat_alert",
            "severity": "high",
            "title": "Heat Stress Alert",
            "message": f"Temperatures reaching {max_temp_next_3d:.1f}°C. Irrigate during early morning or late evening to prevent blossom drop.",
        })
        precautions.append({
            "crop": "Tomato & Chilli",
            "advice": "Apply organic straw mulch around plants to conserve soil moisture and reduce flower drop.",
        })
        precautions.append({
            "crop": "Cotton",
            "advice": "Provide light evening irrigation if soil cracks appear and monitor for sucking pests (whitefly/thrips).",
        })

    if humidity >= 80.0:
        alerts.append({
            "type": "fungal_risk",
            "severity": "medium",
            "title": "High Humidity Fungal Watch",
            "message": f"Relative humidity is {humidity:.0f}%. Monitor Potato, Tomato, and Rice closely for blight and blast lesions.",
        })
        precautions.append({
            "crop": "Rice (Paddy)",
            "advice": "Check leaves for spindle-shaped blast spots; avoid excess urea top-dressing during humid weather.",
        })

    if wind_kmh >= 25.0:
        alerts.append({
            "type": "wind_alert",
            "severity": "medium",
            "title": "Strong Wind Advisory",
            "message": f"Wind speed {wind_kmh:.1f} km/h. Avoid foliar pesticide spraying to prevent drift; stake tall Tomato plants.",
        })

    if not alerts:
        alerts.append({
            "type": "normal",
            "severity": "low",
            "title": "Favorable Field Conditions",
            "message": "No severe weather hazards detected in the immediate forecast. Continue regular irrigation and scouting.",
        })

    if not precautions:
        precautions.extend([
            {
                "crop": "Tomato & Chilli",
                "advice": "Irrigate early morning at root zone; inspect undersides of leaves for whiteflies or curling.",
            },
            {
                "crop": "Potato & Rice",
                "advice": "Maintain balanced moisture without prolonged standing water (for Potato ridges) and follow split nitrogen application.",
            },
        ])

    return alerts, precautions


async def fetch_district_weather(district_name: str) -> Dict[str, Any]:
    district = UP_DISTRICTS.get(district_name) or UP_DISTRICTS["Lucknow"]
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": district["lat"],
        "longitude": district["lon"],
        "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,weather_code",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,wind_speed_10m_max",
        "timezone": "Asia/Kolkata",
        "forecast_days": 7,
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()

        current = data.get("current", {})
        daily_raw = data.get("daily", {})
        dates = daily_raw.get("time", [])
        weekly: List[Dict[str, Any]] = []

        for idx, date_str in enumerate(dates):
            wmo = int((daily_raw.get("weather_code") or [0])[idx])
            weekly.append({
                "date": date_str,
                "condition": WMO_WEATHER_CODES.get(wmo, "Variable"),
                "weather_code": wmo,
                "temp_max": float((daily_raw.get("temperature_2m_max") or [0])[idx]),
                "temp_min": float((daily_raw.get("temperature_2m_min") or [0])[idx]),
                "rain_mm": float((daily_raw.get("precipitation_sum") or [0])[idx]),
                "wind_max_kmh": float((daily_raw.get("wind_speed_10m_max") or [0])[idx]),
            })

        temp_c = float(current.get("temperature_2m", 0.0))
        humidity = float(current.get("relative_humidity_2m", 0.0))
        rain_mm = float(current.get("precipitation", 0.0))
        wind_kmh = float(current.get("wind_speed_10m", 0.0))
        wmo_code = int(current.get("weather_code", 0))

        alerts, precautions = _generate_alerts_and_precautions(temp_c, humidity, wind_kmh, weekly)

        return {
            "weather_available": True,
            "data_source": "Open-Meteo Live Meteorological API",
            "district": district["name"],
            "agro_zone": district["agro_zone"],
            "kvk_center": district["kvk"],
            "coordinates": {"lat": district["lat"], "lon": district["lon"]},
            "current": {
                "temperature_c": temp_c,
                "humidity_percent": humidity,
                "rainfall_mm": rain_mm,
                "wind_speed_kmh": wind_kmh,
                "condition": WMO_WEATHER_CODES.get(wmo_code, "Variable"),
                "observed_at": current.get("time"),
            },
            "weekly_forecast": weekly,
            "alerts": alerts,
            "crop_precautions": precautions,
            "error": None,
        }
    except Exception as exc:
        return {
            "weather_available": False,
            "data_source": "Open-Meteo Live Meteorological API (Unavailable)",
            "district": district["name"],
            "agro_zone": district["agro_zone"],
            "kvk_center": district["kvk"],
            "coordinates": {"lat": district["lat"], "lon": district["lon"]},
            "current": None,
            "weekly_forecast": [],
            "alerts": [
                {
                    "type": "api_unavailable",
                    "severity": "medium",
                    "title": "Live Weather Service Temporarily Unreachable",
                    "message": "Could not reach Open-Meteo live weather servers. KisanMitra AI will never fabricate live weather readings.",
                }
            ],
            "crop_precautions": [],
            "error": str(exc),
        }
