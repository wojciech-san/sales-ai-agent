from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from api.init_db import SessionLocal
from ..models.sales import AllowedMetric, CampaignMetricsResponse, CampaignSummary
from ..security import require_api_key
from ..services import sales_service

router = APIRouter(
    prefix="/api/campaigns",
    tags=["Campaigns"],
    dependencies=[Depends(require_api_key)],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/search", response_model=list[CampaignSummary], operation_id="search_campaigns")
def search_campaigns(q: str = Query(..., min_length=2), limit: int = Query(10, ge=1, le=50), db: Session = Depends(get_db)):
    """Wyszukaj kampanie po nazwie lub ID."""
    return sales_service.search_campaigns(db, query_text=q, limit=limit)


@router.get("/{campaign_id}/metrics", response_model=CampaignMetricsResponse, operation_id="get_campaign_metrics")
def get_campaign_metrics(
    campaign_id: str,
    metrics: list[AllowedMetric] = Query(default=["sales_amount", "gm1_amount", "roi"]),
    market: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    """Pobierz wybrane metryki dla kampanii."""
    data = sales_service.get_campaign_metrics(db, campaign_id=campaign_id, metrics=list(metrics), market=market)
    if not data:
        raise HTTPException(status_code=404, detail=f"Nie znaleziono kampanii '{campaign_id}'.")
    return data