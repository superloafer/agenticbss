"""
Customer Router -- Customer 360 data for Care Console
"""

from fastapi import APIRouter
from backend.models.schemas import CustomerOut, ApiResponse
from backend.database import fetch_all, fetch_one, fetch_where

router = APIRouter(prefix="/api/customers", tags=["Customers"])


@router.get("", response_model=ApiResponse)
async def list_customers():
    rows = fetch_all("customers")
    return ApiResponse(data=[CustomerOut(**r) for r in rows])


@router.get("/{customer_id}", response_model=ApiResponse)
async def get_customer(customer_id: str):
    row = fetch_one("customers", customer_id)
    if not row:
        return ApiResponse(success=False, message="Customer not found")
    return ApiResponse(data=CustomerOut(**row))


@router.get("/{customer_id}/cases", response_model=ApiResponse)
async def get_customer_cases(customer_id: str):
    rows = fetch_where("cases", "customer_id = ?", (customer_id,), limit=50)
    return ApiResponse(data=rows)
