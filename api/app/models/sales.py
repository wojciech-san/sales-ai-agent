from datetime import date
from typing import Literal
from pydantic import BaseModel, ConfigDict

AllowedMetric = Literal[
    "sales_amount",
    "gm1_amount",
    "mktg_cost",
    "orders_count",
    "roi",
    "conversion_pct",
]


class CampaignSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    campaign_id: str
    name: str
    market: str
    currency: str


class CampaignMetricsResponse(BaseModel):
    campaign_id: str
    name: str
    market: str
    currency: str
    metrics: dict[str, float | int | None]


class SalesSummaryResponse(BaseModel):
    start_date: date
    end_date: date
    status_filter: str | None = None
    orders_count: int
    total_sales: float
    currency: str