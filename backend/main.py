from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import fx, markets, rates, signal

app = FastAPI(title="Financial Pulse")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

app.include_router(fx.router, prefix="/api/fx", tags=["fx"])
app.include_router(markets.router, prefix="/api/markets", tags=["markets"])
app.include_router(rates.router, prefix="/api/rates", tags=["rates"])
app.include_router(signal.router, prefix="/api/signal", tags=["signal"])


@app.get("/api/health")
def health():
    return {"status": "ok"}
