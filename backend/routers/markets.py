import yfinance as yf
from fastapi import APIRouter
from cache import get_cached, set_cached

router = APIRouter()
MARKETS_TTL = 300  # 5 minutes

INDICES = {
    "sp500":   {"symbol": "^GSPC",  "label": "S&P 500"},
    "ftse100": {"symbol": "^FTSE",  "label": "FTSE 100"},
    "dax":     {"symbol": "^GDAXI", "label": "DAX"},
    "nasdaq":  {"symbol": "^IXIC",  "label": "Nasdaq"},
    "nikkei":  {"symbol": "^N225",  "label": "Nikkei 225"},
}


def _fetch_index(meta: dict) -> dict:
    symbols = [meta["symbol"]]
    if "alt_symbol" in meta:
        symbols.append(meta["alt_symbol"])

    last_exc = None
    for symbol in symbols:
        try:
            info = yf.Ticker(symbol).fast_info
            return {
                "label": meta["label"],
                "price": info.last_price,
                "previous_close": info.previous_close,
                "change_pct": round(
                    (info.last_price - info.previous_close) / info.previous_close * 100, 2
                ),
            }
        except Exception as exc:
            last_exc = exc

    return {"label": meta["label"], "unavailable": True, "error": str(last_exc)}


@router.get("/indices")
def get_indices():
    cached = get_cached("markets_indices", MARKETS_TTL)
    if cached:
        return cached

    result = {key: _fetch_index(meta) for key, meta in INDICES.items()}

    set_cached("markets_indices", result)
    return result
