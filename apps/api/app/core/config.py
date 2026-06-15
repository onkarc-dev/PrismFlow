"""PRISMFlow configuration — supports both SQLite (local) and PostgreSQL (production).

Priority order:
1. Explicit environment variables / .env file
2. DATABASE_URL for db (postgres:// prefix = PostgreSQL, else SQLite)
3. Safe defaults for local demo
"""
from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Optional


class Settings:
    """Simple settings loader — no pydantic-settings required, works offline."""

    def __init__(self):
        # Load .env if python-dotenv available (optional)
        try:
            from dotenv import load_dotenv
            env_path = Path(__file__).resolve().parents[4] / ".env"
            if env_path.exists():
                load_dotenv(env_path)
        except ImportError:
            pass

        self.project_root: Path = Path(__file__).resolve().parents[4]
        self.api_root: Path = Path(__file__).resolve().parents[2]

        # Database
        raw_db_url = os.getenv("DATABASE_URL", "")
        if raw_db_url.startswith("postgres"):
            self.database_url: str = raw_db_url
            self.db_backend: str = "postgresql"
        else:
            self.database_path: str = os.getenv("DATABASE_PATH", "prismflow.db")
            self.database_url = f"sqlite:///{self.api_root / self.database_path}"
            self.db_backend = "sqlite"

        # Redis / queue
        self.redis_url: str = os.getenv("REDIS_URL", "")

        # Auth
        self.secret_key: str = os.getenv("PRISMFLOW_SECRET_KEY", "dev-insecure-default-key-change-in-prod")
        self.session_ttl_seconds: int = int(os.getenv("SESSION_TTL_SECONDS", "604800"))

        # Outputs
        self.outputs_root: str = os.getenv("OUTPUTS_ROOT", "outputs")

        # Product safety — ALWAYS paper/backtest only
        self.safe_mode: bool = True
        self.real_money_enabled: bool = False
        self.broker_integration_enabled: bool = False

        # Server
        self.api_host: str = os.getenv("API_HOST", "127.0.0.1")
        self.api_port: int = int(os.getenv("API_PORT", "8000"))

        # CORS
        cors_raw = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000")
        self.cors_origins: list[str] = [o.strip() for o in cors_raw.split(",") if o.strip()]

    @property
    def db_file(self) -> Path:
        """SQLite file path — only meaningful when db_backend == 'sqlite'."""
        return self.api_root / getattr(self, "database_path", "prismflow.db")

    @property
    def outputs_dir(self) -> Path:
        p = Path(self.outputs_root)
        return p if p.is_absolute() else self.project_root / p

    @property
    def engine_binary(self) -> Path:
        override = os.getenv("ENGINE_BINARY_PATH", "")
        if override:
            return Path(override)
        if sys.platform.startswith("win"):
            return self.project_root / "build" / "Release" / "prism_backtest.exe"
        # Try build_fresh first, then build
        fresh = self.project_root / "build_fresh" / "prism_backtest"
        if fresh.exists():
            return fresh
        return self.project_root / "build" / "prism_backtest"

    def is_postgres(self) -> bool:
        return self.db_backend == "postgresql"

    def has_redis(self) -> bool:
        return bool(self.redis_url)

    def __repr__(self) -> str:
        return (
            f"Settings(db_backend={self.db_backend}, "
            f"has_redis={self.has_redis()}, "
            f"safe_mode={self.safe_mode})"
        )


settings = Settings()
