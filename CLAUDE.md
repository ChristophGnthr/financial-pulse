# Financial Pulse — Claude Code Guide

## Project Overview
A personal cross-border financial dashboard tracking FX rates (GBP/USD, EUR/USD),
equity indices (S&P 500, FTSE 100, DAX), US interest rates, and a GBP/USD transfer
signal to help time UK savings transfers to the US via Wise.

## Stack
- **Backend:** Python 3.11+, FastAPI, uvicorn
- **Frontend:** React 18, Vite, Recharts (for sparklines)
- **APIs used:**
  - FX: `https://api.frankfurter.app` — no key required
  - Equities: `yfinance` Python library — no key required
  - Rates: FRED API — `https://api.stlouisfed.org/fred/series/observations`
    - Key stored in `.env` as `FRED_API_KEY`
    - Series used: `MORTGAGE30US` (30yr fixed), `DGS10` (10yr UST), `IRLTLT01GBM156N` (UK Gilt)

## Project Structure
```
financial-pulse/
├── CLAUDE.md                  ← you are here
├── .env                       ← secrets, never committed
├── .env.example               ← committed template
├── backend/
│   ├── main.py                ← FastAPI app, CORS, router registration
│   ├── cache.py               ← simple in-memory cache (dict + timestamp)
│   ├── requirements.txt
│   └── routers/
│       ├── fx.py              ← GET /fx/rates, GET /fx/history/{pair}
│       ├── markets.py         ← GET /markets/indices
│       ├── rates.py           ← GET /rates/interest
│       └── signal.py          ← GET /signal/transfer (GBP/USD vs 90d avg)
└── frontend/
    ├── index.html
    ├── vite.config.js         ← proxy /api → localhost:8000
    ├── package.json
    └── src/
        ├── App.jsx            ← layout, auto-refresh every 5 min
        ├── hooks/
        │   └── useMarketData.js  ← shared fetch hook with loading/error state
        └── components/
            ├── FXCard.jsx        ← currency pair + sparkline + vs-avg badge
            ├── MarketCard.jsx    ← index price + daily change
            ├── RatesCard.jsx     ← mortgage rate + yield
            └── TransferSignal.jsx ← GBB/USD signal: Above / Below / Neutral
```

## Conventions
- **Backend:** One router file per domain (fx, markets, rates, signal). Each router
  owns its own cache entry. No global state outside `cache.py`.
- **Frontend:** One component per card type. All data fetching goes through the
  `useMarketData` hook — no raw `fetch` calls in components.
- **Naming:** snake_case in Python, camelCase in JS/JSX, kebab-case for CSS classes.
- **Error handling:** Backend returns `{"error": "..."}` with appropriate HTTP status.
  Frontend components render an error state if the hook returns an error.
- **Environment:** All secrets via `.env` / `python-dotenv`. Never hardcode API keys.

## Key API Patterns

### Frankfurter (FX)
```
- Always use `httpx.AsyncClient(follow_redirects=True)` — 
  Frankfurter redirects HTTP to HTTPS and httpx doesn't follow 
  redirects by default.
GET https://api.frankfurter.app/latest?from=GBP&to=USD,EUR
GET https://api.frankfurter.app/{start_date}..?from=GBP&to=USD  ← history
```

### yfinance (Equities)
```python
import yfinance as yf
ticker = yf.Ticker("^GSPC")   # S&P 500
ticker = yf.Ticker("^FTSE")   # FTSE 100
ticker = yf.Ticker("^GDAXI")  # DAX
info = ticker.fast_info        # use fast_info, not .info (much faster)
```

### FRED API (Rates)
```
GET https://api.stlouisfed.org/fred/series/observations
  ?series_id=MORTGAGE30US
  &api_key={FRED_API_KEY}
  &sort_order=desc
  &limit=1
  &file_type=json
```

## Cache Strategy
- Cache TTL: **5 minutes** for FX and equities, **1 hour** for FRED rates (weekly data)
- Cache lives in `cache.py` as a simple module-level dict: `{key: (data, timestamp)}`
- Helper: `get_cached(key, ttl_seconds)` → returns data or None

## Dev Commands
```bash
# Backend
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000

# Frontend
cd frontend
npm install
npm run dev          # runs on :5173, proxies /api → :8000
```

## Frontend Proxy (vite.config.js)
```js
server: {
  proxy: {
    '/api': { target: 'http://localhost:8000', changeOrigin: true }
  }
}
```
This means all frontend fetch calls use `/api/fx/rates`, not `http://localhost:8000`.

## Transfer Signal Logic
- Fetch 90 days of GBP/USD daily close from Frankfurter
- Calculate 90-day average
- Compare to today's rate:
  - > avg + 0.5%  → "Above Average — good time to transfer"
  - < avg - 0.5%  → "Below Average — consider waiting"
  - Otherwise     → "Near Average"
- Threshold (0.5%) is a constant in `signal.py`, easy to tune

## What's Not Here (yet)
- Authentication — not needed for local personal use
- Database — in-memory cache only for now; could add SQLite for history later
- Deployment — local only for now; Fly.io or Railway are good next steps
