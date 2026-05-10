import os
import httpx
from fastapi import APIRouter, HTTPException
from dotenv import load_dotenv
from cache import get_cached, set_cached

load_dotenv()

router = APIRouter()
RATES_TTL = 3600  # 1 hour

FRED_BASE = "https://api.stlouisfed.org/fred/series/observations"

SERIES = {
    "mortgage_30yr": "MORTGAGE30US",
    "treasury_10yr": "DGS10",
    "uk_gilt_10yr":  "IRLTLT01GBM156N",
}


async def _fetch_fred(series_id: str, api_key: str):
    async with httpx.AsyncClient(follow_redirects=True) as client:
        resp = await client.get(
            FRED_BASE,
            params={
                "series_id": series_id,
                "api_key": api_key,
                "sort_order": "desc",
                "limit": 5,
                "file_type": "json",
            },
        )
    if resp.status_code != 200:
        return None, None
    obs = resp.json().get("observations", [])
    if not obs:
        return None, None
    for o in obs:
        value = o.get("value", ".")
        if value != ".":
            return float(value), o["date"]
    return None, None


@router.get("/interest/refresh")
async def refresh_interest_rates():
    from cache import _cache
    _cache.pop("rates_interest", None)
    return await get_interest_rates()


@router.get("/interest")
async def get_interest_rates():
    cached = get_cached("rates_interest", RATES_TTL)
    if cached:
        return cached

    api_key = os.getenv("FRED_API_KEY")
    if not api_key:
        raise HTTPException(500, detail={"error": "FRED_API_KEY not configured"})

    result = {}
    for key, series_id in SERIES.items():
        rate, date = await _fetch_fred(series_id, api_key)
        result[key] = {"series_id": series_id, "rate": rate, "date": date}

    set_cached("rates_interest", result)
    return result

@router.get("/debug")
async def debug_fred():
    api_key = os.getenv("FRED_API_KEY")
    async with httpx.AsyncClient(follow_redirects=True) as client:
        resp = await client.get(
            FRED_BASE,
            params={
                "series_id": "MORTGAGE30US",
                "api_key": api_key,
                "sort_order": "desc",
                "limit": 5,
                "file_type": "json",
            },
        )
    return {"status": resp.status_code, "body": resp.json()}