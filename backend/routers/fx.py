import httpx
from datetime import date, timedelta
from fastapi import APIRouter, HTTPException
from cache import get_cached, set_cached

router = APIRouter()
FX_TTL = 300  # 5 minutes
FRANKFURTER_BASE = "https://api.frankfurter.app"

VALID_PAIRS = {
    "GBP-USD": ("GBP", "USD"),
    "EUR-USD": ("EUR", "USD"),
    "USD-JPY": ("USD", "JPY"),
}


@router.get("/rates")
async def get_fx_rates():
    """
    Latest rates for GBP/USD, EUR/USD, USD/JPY in market convention.
    Returns a list of {pair, rate, date} objects.
    """
    cached = get_cached("fx_rates", FX_TTL)
    if cached:
        return cached

    async with httpx.AsyncClient(follow_redirects=True) as client:
        try:
            resp = await client.get(
                f"{FRANKFURTER_BASE}/latest",
                params={"from": "USD", "to": "GBP,EUR,JPY"},
                timeout=10,
            )
            resp.raise_for_status()
            data = resp.json()
        except Exception as e:
            raise HTTPException(status_code=502, detail=f"FX fetch failed: {e}")

    usd_rates = data["rates"]
    result = [
        {"pair": "GBP/USD", "rate": round(1 / usd_rates["GBP"], 5), "date": data["date"]},
        {"pair": "EUR/USD", "rate": round(1 / usd_rates["EUR"], 5), "date": data["date"]},
        {"pair": "USD/JPY", "rate": round(usd_rates["JPY"], 3),     "date": data["date"]},
    ]
    set_cached("fx_rates", result)
    return result


@router.get("/history/{pair}")
async def get_history(pair: str):
    pair = pair.upper()
    if pair not in VALID_PAIRS:
        raise HTTPException(400, detail={"error": f"Unsupported pair. Valid: {list(VALID_PAIRS.keys())}"})

    cache_key = f"fx_history_{pair}"
    cached = get_cached(cache_key, FX_TTL)
    if cached:
        return cached

    base, to = VALID_PAIRS[pair]
    start = (date.today() - timedelta(days=90)).isoformat()

    async with httpx.AsyncClient(follow_redirects=True) as client:
        resp = await client.get(
            f"{FRANKFURTER_BASE}/{start}..",
            params={"from": base, "to": to},
        )

    if resp.status_code != 200:
        raise HTTPException(502, detail={"error": "FX history API unavailable"})

    raw = resp.json()
    history = [
        {"date": d, "rate": rates[to]}
        for d, rates in sorted(raw["rates"].items())
    ]
    result = {"pair": pair, "history": history}
    set_cached(cache_key, result)
    return result