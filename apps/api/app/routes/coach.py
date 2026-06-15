"""Quant Coach report routes — expectancy, MC, walk-forward, stress test, lifestyle fit."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from app.db import get_conn, row_to_dict
from app.core.config import settings
from app.deps import current_user
from app.services.coach import read_coach_report

router = APIRouter()


@router.get("/{job_id}/coach-report", summary="Get Quant Coach analysis for a completed job")
def coach_report(job_id: str, user=Depends(current_user)):
    """
    Returns full Quant Coach report including:
    - Expectancy (avg R)
    - Monte Carlo (p50, p05, p95, p99 final R and drawdown)
    - Walk-forward stability test
    - Stress test (slippage, volatility shock, etc.)
    - Lifestyle fit score (signals/week, monitoring burden)
    - Behavioral discipline metrics
    - Objective pass/fail verdict
    """
    p = "?" if not settings.is_postgres() else "%s"
    with get_conn() as conn:
        report_row = conn.execute(
            f"SELECT summary_json FROM reports WHERE job_id={p}",
            (job_id,)
        ).fetchone()
    if not report_row:
        raise HTTPException(status_code=404, detail="Report not found. Run backtest first.")

    # Parse stored report (or regenerate from output files)
    import json
    stored = json.loads(report_row_to_dict(report_row).get("summary_json", "{}"))
    return stored or {"message": "Report generation in progress"}


@router.get("/{job_id}/strengths-weaknesses", summary="AI-analyzed strategy strengths and weaknesses")
def strengths_weaknesses(job_id: str, user=Depends(current_user)):
    """Returns structured analysis of what the strategy does well vs. poorly."""
    p = "?" if not settings.is_postgres() else "%s"
    with get_conn() as conn:
        row = conn.execute(
            f"SELECT summary_json FROM reports WHERE job_id={p}",
            (job_id,)
        ).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Report not found")
    import json
    data = json.loads(row_to_dict(row).get("summary_json", "{}"))
    return {
        "strengths": data.get("strengths", []),
        "weaknesses": data.get("weaknesses", []),
    }
