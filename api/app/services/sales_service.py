from datetime import date
from sqlalchemy import func
from sqlalchemy.orm import Session
from api.init_db import Campaign, Order
from ..config import settings


def search_campaigns(db: Session, query_text: str, limit: int = 10) -> list[Campaign]:
    pattern = f"%{query_text.strip()}%"
    return (
        db.query(Campaign)
        .filter((Campaign.name.ilike(pattern)) | (Campaign.campaign_id.ilike(pattern)))
        .order_by(Campaign.campaign_id)
        .limit(limit)
        .all()
    )


def get_campaign_metrics(
    db: Session,
    campaign_id: str,
    metrics: list[str],
    market: str | None = None,
) -> dict | None:
    query = db.query(Campaign).filter(Campaign.campaign_id == campaign_id.strip().upper())
    if market:
        query = query.filter(func.upper(Campaign.market) == market.strip().upper())

    row = query.first()
    if not row:
        return None

    all_metrics: dict[str, float | int | None] = {
        "sales_amount": round(row.sales_amount, 2),
        "gm1_amount": round(row.gm1_amount, 2),
        "mktg_cost": round(row.mktg_cost, 2),
        "orders_count": row.orders_count,
        "roi": round(row.gm1_amount / row.mktg_cost, 2) if row.mktg_cost > 0 else None,
        "conversion_pct": round((row.orders_count / row.clicks_count) * 100, 2) if row.clicks_count > 0 else None,
    }

    return {
        "campaign_id": row.campaign_id,
        "name": row.name,
        "market": row.market,
        "currency": row.currency,
        "metrics": {m: all_metrics.get(m) for m in metrics},
    }


def get_sales_summary(
    db: Session,
    start_date: date,
    end_date: date,
    status: str | None = None,
) -> dict:
    filters = [Order.sale_date >= start_date, Order.sale_date <= end_date]
    if status:
        filters.append(Order.status == status.strip().lower())

    agg = (
        db.query(
            func.count(Order.id).label("cnt"),
            func.coalesce(func.sum(Order.amount), 0.0).label("total"),
        )
        .filter(*filters)
        .one()
    )

    return {
        "start_date": start_date,
        "end_date": end_date,
        "status_filter": status,
        "orders_count": int(agg.cnt),
        "total_sales": round(float(agg.total), 2),
        "currency": settings.default_currency,
    }