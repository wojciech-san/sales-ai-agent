from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from api.init_db import SessionLocal
from ..models.sales import SalesSummaryResponse
from ..security import require_api_key
from ..services import sales_service

router = APIRouter(
    prefix="/api/sales",
    tags=["Sales"],
    dependencies=[Depends(require_api_key)],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/summary", response_model=SalesSummaryResponse, operation_id="get_sales_summary")
def sales_summary(
    start_date: date = Query(...),
    end_date: date = Query(...),
    status: str | None = Query(default=None, description="Opcjonalny status: zrealizowane, wysłane, anulowane"),
    db: Session = Depends(get_db),
):
    """Pobierz sumę sprzedaży i liczbę zamówień w zadanym okresie."""
    if end_date < start_date:
        raise HTTPException(status_code=400, detail="end_date musi być równe lub późniejsze niż start_date.")
    return sales_service.get_sales_summary(db, start_date=start_date, end_date=end_date, status=status)