from typing import Any, Dict, List, Optional
import httpx

from app.config import get_settings
from app.services.up_data import SAMPLE_MANDI_RECORDS


AGMARKNET_RESOURCE_ID = "9ef84268-d588-465a-a308-a864a43d0070"


def _normalize_crop_name(commodity: str) -> str:
    c = commodity.strip().lower()
    if "tomato" in c:
        return "Tomato"
    if "potato" in c:
        return "Potato"
    if "paddy" in c or "rice" in c:
        return "Rice"
    if "chilli" in c or "chillies" in c:
        return "Chilli"
    if "cotton" in c:
        return "Cotton"
    return commodity.strip().title()


async def fetch_mandi_prices(
    crop: Optional[str] = None,
    district: Optional[str] = None,
    search: Optional[str] = None,
) -> Dict[str, Any]:
    settings = get_settings()

    if settings.data_gov_api_key:
        try:
            params: Dict[str, Any] = {
                "api-key": settings.data_gov_api_key,
                "format": "json",
                "limit": 100,
                "filters[state]": "Uttar Pradesh",
            }
            if district and district != "All":
                params["filters[district]"] = district

            url = f"https://api.data.gov.in/resource/{AGMARKNET_RESOURCE_ID}"
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(url, params=params)
                resp.raise_for_status()
                payload = resp.json()

            raw_records = payload.get("records", [])
            live_items: List[Dict[str, Any]] = []
            for rec in raw_records:
                rec_crop = _normalize_crop_name(str(rec.get("commodity", "")))
                rec_district = str(rec.get("district", "")).strip()
                rec_mandi = str(rec.get("market", "")).strip()
                rec_variety = str(rec.get("variety", "Standard")).strip()

                if crop and crop != "All" and rec_crop.lower() != crop.lower():
                    continue
                if search:
                    q = search.lower()
                    if q not in rec_crop.lower() and q not in rec_district.lower() and q not in rec_mandi.lower():
                        continue

                try:
                    min_p = float(rec.get("min_price", 0))
                    max_p = float(rec.get("max_price", 0))
                    modal_p = float(rec.get("modal_price", 0))
                except (TypeError, ValueError):
                    continue

                live_items.append({
                    "crop": rec_crop,
                    "variety": rec_variety,
                    "mandi": rec_mandi,
                    "district": rec_district,
                    "min_price": min_p,
                    "max_price": max_p,
                    "modal_price": modal_p,
                    "arrival_date": rec.get("arrival_date"),
                    "trend": [modal_p],
                    "data_source": "live_agmarknet",
                })

            if live_items:
                return {
                    "data_source": "live_agmarknet",
                    "is_sample_data": False,
                    "source_label": "Live Agmarknet / data.gov.in (Uttar Pradesh)",
                    "unit": "INR / Quintal (100 kg)",
                    "records": live_items,
                    "notice": None,
                }
        except Exception as exc:
            fallback_notice = (
                f"Live Agmarknet API request failed ({exc}). Showing clearly labeled sample/reference UP mandi prices."
            )
            return _build_sample_response(crop, district, search, notice=fallback_notice)

    return _build_sample_response(
        crop,
        district,
        search,
        notice=(
            "Sample / Reference Data Mode: Set DATA_GOV_API_KEY in backend/.env to fetch live Agmarknet "
            "daily mandi prices from data.gov.in."
        ),
    )


def _build_sample_response(
    crop: Optional[str],
    district: Optional[str],
    search: Optional[str],
    notice: str,
) -> Dict[str, Any]:
    filtered: List[Dict[str, Any]] = []
    for item in SAMPLE_MANDI_RECORDS:
        if crop and crop != "All" and item["crop"].lower() != crop.lower():
            continue
        if district and district != "All" and item["district"].lower() != district.lower():
            continue
        if search:
            q = search.lower()
            if (
                q not in item["crop"].lower()
                and q not in item["district"].lower()
                and q not in item["mandi"].lower()
                and q not in item["variety"].lower()
            ):
                continue
        filtered.append({**item, "arrival_date": "Reference Dataset", "data_source": "sample_reference"})

    return {
        "data_source": "sample_reference",
        "is_sample_data": True,
        "source_label": "Sample / Reference UP Mandi Rates (Not Live Exchange Data)",
        "unit": "INR / Quintal (100 kg)",
        "records": filtered,
        "notice": notice,
    }
