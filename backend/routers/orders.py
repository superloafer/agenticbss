"""
Order Router -- Order management for BSS Ops Center
"""

from fastapi import APIRouter
from backend.models.schemas import OrderOut, ApiResponse
from backend.database import fetch_all, fetch_one

router = APIRouter(prefix="/api/orders", tags=["Orders"])


@router.get("", response_model=ApiResponse)
async def list_orders():
    rows = fetch_all("orders")
    return ApiResponse(data=[OrderOut(**r) for r in rows])


@router.get("/{order_id}", response_model=ApiResponse)
async def get_order(order_id: str):
    row = fetch_one("orders", order_id)
    if not row:
        return ApiResponse(success=False, message="Order not found")
    return ApiResponse(data=OrderOut(**row))
