"""
Offer Router -- CRUD + lifecycle for telecom offers
"""

from fastapi import APIRouter
from typing import List
from backend.models.schemas import OfferCreate, OfferOut, ApiResponse
from backend.database import fetch_all, fetch_one, insert, update
from backend.bpm_engine import engine

router = APIRouter(prefix="/api/offers", tags=["Offers"])


@router.get("", response_model=ApiResponse)
async def list_offers():
    rows = fetch_all("offers")
    return ApiResponse(data=[OfferOut(**r) for r in rows])


@router.get("/{offer_id}", response_model=ApiResponse)
async def get_offer(offer_id: str):
    row = fetch_one("offers", offer_id)
    if not row:
        return ApiResponse(success=False, message="Offer not found")
    return ApiResponse(data=OfferOut(**row))


@router.post("", response_model=ApiResponse)
async def create_offer(payload: OfferCreate):
    offer_id = insert("offers", {
        "name": payload.name,
        "price": payload.price,
        "data_gb": payload.data_gb,
        "contract_months": payload.contract_months,
        "segment": payload.segment,
        "status": "draft",
        "validation_status": "PENDING",
    })
    # Auto-start BPM workflow
    wf = engine.start("OfferCreation", {"offer_id": offer_id, "validation_passed": True})
    return ApiResponse(
        message=f"Offer {offer_id} created. Workflow {wf.wf_id} started.",
        data={"offer_id": offer_id, "workflow_id": wf.wf_id}
    )


@router.post("/{offer_id}/publish", response_model=ApiResponse)
async def publish_offer(offer_id: str):
    update("offers", offer_id, {"status": "published"})
    return ApiResponse(message=f"Offer {offer_id} published.")
