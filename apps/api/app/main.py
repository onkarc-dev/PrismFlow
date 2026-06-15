"""PRISMFlow FastAPI application entry point."""
from __future__ import annotations

import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.db import init_db
from app.routes import auth, strategies, jobs, reports, analytics, coach, journal, live_paper
from app.routes.system import router as system_router
from app.services.job_queue import build_queue
import app.services.job_queue as jq_module


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown lifecycle."""
    # Initialize database schema
    init_db()
    # Wire up best available job queue
    jq_module.queue = build_queue()
    print(f"[PRISMFlow] DB backend: {settings.db_backend}")
    print(f"[PRISMFlow] Queue: {jq_module.queue.stats()['backend']}")
    print(f"[PRISMFlow] Safe mode: paper/backtest only, no real-money execution")
    yield
    # Shutdown hooks (none needed currently)


app = FastAPI(
    title="PRISMFlow API",
    version="3.0.0",
    description=(
        "PRISMFlow — BTC-only paper trading Personal Quant Operating System. "
        "Paper/backtest analytics only. Not financial advice. No real-money execution."
    ),
    lifespan=lifespan,
)

# CORS — restrict in production via CORS_ORIGINS env var
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins if settings.cors_origins else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Request timing middleware ────────────────────────────────────────────────
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start = time.perf_counter()
    response: Response = await call_next(request)
    elapsed_ms = round((time.perf_counter() - start) * 1000, 1)
    response.headers["X-Process-Time-Ms"] = str(elapsed_ms)
    response.headers["X-PRISMFlow-Safe-Mode"] = "paper-backtest-only"
    return response


# ─── Top-level health (no auth required) ────────────────────────────────────
@app.get("/health", tags=["system"], summary="API liveness probe")
def health():
    return {
        "status": "ok",
        "product": "PRISMFlow",
        "version": "3.0.0",
        "safe_mode": True,
        "real_money_enabled": False,
        "disclaimer": "Paper/backtest analytics only. Not financial advice.",
    }


# ─── Routers ──────────────────────────────────────────────────────────────────
app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(strategies.router, prefix="/strategies", tags=["strategies"])
app.include_router(jobs.router, prefix="/jobs", tags=["jobs"])
app.include_router(reports.router, prefix="/reports", tags=["reports"])
app.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
app.include_router(coach.router, prefix="/coach", tags=["quant-coach"])
app.include_router(journal.router, prefix="/journal", tags=["journal-behavior"])
app.include_router(system_router, prefix="/system", tags=["system"])
app.include_router(live_paper.router, prefix="/live-paper", tags=["live-paper"])
