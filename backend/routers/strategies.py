"""
Strategy Router -- Competitive intelligence & recommendations
"""

from fastapi import APIRouter
from backend.models.schemas import StrategyOut, ApiResponse
from backend.database import fetch_all, fetch_one
import json

router = APIRouter(prefix="/api/strategies", tags=["Strategies"])


@router.get("", response_model=ApiResponse)
async def list_strategies():
    rows = fetch_all("strategies")
    out = []
    for r in rows:
        try:
            strategies = json.loads(r["strategies_json"])
        except Exception:
            strategies = []
        out.append({
            **r,
            "strategies": strategies,
        })
    return ApiResponse(data=out)


@router.get("/{strategy_id}", response_model=ApiResponse)
async def get_strategy(strategy_id: str):
    row = fetch_one("strategies", strategy_id)
    if not row:
        return ApiResponse(success=False, message="Strategy not found")
    try:
        strategies = json.loads(row["strategies_json"])
    except Exception:
        strategies = []
    return ApiResponse(data={**row, "strategies": strategies})
