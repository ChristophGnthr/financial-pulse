import yfinance as yf
from fastapi import APIRouter
from cache import get_cached, set_cached

router = APIRouter()
MARKETS_TTL = 300  # 5 minutes

INDICES = {
    "sp500":   {"symbol": "^GSPC",  "label": "S&P 500"},
    "ftse100": {"symbol": "^FTSE",  "label": "FTSE 100"},
    "dax":     {"symbol": "^GDAXI", "label": "DAX"},
}


@router.get("/indices")
def get_indices():
    cached = get_cached("markets_indices", MARKETS_TTL)
    if cached:
        return cached

    result = {}
    for key, meta in INDICES.items():
        try:
            info = yf.Ticker(meta["symbol"]).fast_info
            result[key] = {
                "label": meta["label"],
                "price": info.last_price,
                "previous_close": info.previous_close,
                "change_pct": round(
                    (info.last_price - info.previous_close) / info.previous_close * 100, 2
                ),
            }
        except Exception as exc:
            result[key] = {"label": meta["label"], "error": str(exc)}

    set_cached("markets_indices", result)
    return result
