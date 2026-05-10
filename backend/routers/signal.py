import statistics
import httpx
from datetime import date, timedelta
from fastapi import APIRouter, HTTPException
from cache import get_cached, set_cached

router = APIRouter()
SIGNAL_TTL = 300   # 5 minutes
THRESHOLD = 0.005  # 0.5%


@router.get("/transfer")
async def get_transfer_signal():
    cached = get_cached("signal_transfer", SIGNAL_TTL)
    if cached:
        return cached

    start = (date.today() - timedelta(days=90)).isoformat()

    async with httpx.AsyncClient(follow_redirects=True) as client:
        resp = await client.get(
            f"https://api.frankfurter.app/{start}..",
            params={"from": "GBP", "to": "USD"},
        )
    
    if resp.status_code != 200:
        raise HTTPException(502, detail={"error": "FX API unavailable"})

    history = resp.json().get("rates", {})
    if not history:
        raise HTTPException(502, detail={"error": "No historical rates returned"})

    daily_rates = [v["USD"] for v in history.values()]
    avg = statistics.mean(daily_rates)
    today_rate = daily_rates[-1]

    if today_rate > avg * (1 + THRESHOLD):
        signal, message = "above", "Above Average — good time to transfer"
    elif today_rate < avg * (1 - THRESHOLD):
        signal, message = "below", "Below Average — consider waiting"
    else:
        signal, message = "neutral", "Near Average"

    result = {
        "signal": signal,
        "message": message,
        "today_rate": today_rate,
        "avg_90d": round(avg, 5),
        "threshold_pct": THRESHOLD * 100,
    }
    set_cached("signal_transfer", result)
    return result
