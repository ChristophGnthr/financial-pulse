import httpx
from datetime import date, timedelta
from fastapi import APIRouter, HTTPException
from cache import get_cached, set_cached

router = APIRouter()
FX_TTL = 300  # 5 minutes


VALID_PAIRS = {
    "GBP-USD": ("GBP", "USD"),
    "GBP-EUR": ("GBP", "EUR"),
    "EUR-USD": ("EUR", "USD"),
}


@router.get("/rates")
async def get_rates():
    cached = get_cached("fx_rates", FX_TTL)
    if cached:
        return cached

    async with httpx.AsyncClient(follow_redirects=True) as client:
        resp = await client.get(
            "https://api.frankfurter.app/latest",
            params={"from": "GBP", "to": "USD,EUR"},
        )
    
    if resp.status_code != 200:
        raise HTTPException(502, detail={"error": f"FX API unavailable - status {resp.status_code} - {resp.text}"})
    
    data = resp.json()
    set_cached("fx_rates", data)
    return data


@router.get("/history/{pair}")
async def get_history(pair: str):
    pair = pair.upper()
    if pair not in VALID_PAIRS:
        raise HTTPException(400, detail={"error": "Unsupported pair"})

    cache_key = f"fx_history_{pair}"
    cached = get_cached(cache_key, FX_TTL)
    if cached:
        return cached

    base, to = VALID_PAIRS[pair]
    start = (date.today() - timedelta(days=90)).isoformat()

    async with httpx.AsyncClient(follow_redirects=True) as client:
        resp = await client.get(
            f"https://api.frankfurter.app/{start}..",
            params={"from": base, "to": to},
        )
    
    if resp.status_code != 200:
        raise HTTPException(502, detail={"error": "FX history API unavailable"})

    data = resp.json()
    set_cached(cache_key, data)
    return data

