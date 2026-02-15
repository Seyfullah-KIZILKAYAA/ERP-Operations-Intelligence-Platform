"""Pydantic şemaları — API request/response doğrulama."""

from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field


# ── Dashboard ──

class KpiSummary(BaseModel):
    total_revenue: Decimal
    total_orders: int
    active_customers: int
    anomaly_count: int
    avg_order_value: Decimal
    mom_growth_pct: Optional[float] = None


class RevenueTrend(BaseModel):
    period: str
    revenue: Decimal
    order_count: int


# ── Forecast ──

class ForecastItem(BaseModel):
    forecast_date: date
    predicted_value: Decimal
    lower_bound: Optional[Decimal] = None
    upper_bound: Optional[Decimal] = None


class ForecastResponse(BaseModel):
    model_name: str
    horizon_days: int
    forecasts: list[ForecastItem]
    metrics: Optional[dict] = None


# ── Anomaly ──

class AnomalyItem(BaseModel):
    id: int
    entity_type: str
    entity_id: int
    anomaly_score: float
    anomaly_type: Optional[str] = None
    description: Optional[str] = None
    detected_at: datetime
    is_reviewed: bool


class AnomalyStats(BaseModel):
    total_anomalies: int
    anomaly_rate_pct: float
    total_risk_amount: Decimal
    unreviewed_count: int


# ── Segments ──

class SegmentOverview(BaseModel):
    segment_id: int
    segment_label: str
    customer_count: int
    avg_recency: float
    avg_frequency: float
    avg_monetary: Decimal


class CustomerSegmentDetail(BaseModel):
    customer_id: int
    customer_title: str
    segment_label: str
    rfm_score: str
    recency_days: int
    frequency_count: int
    monetary_total: Decimal


# ── Narrative ──

class NarrativeRequest(BaseModel):
    report_type: str = Field(..., description="'daily' | 'anomaly' | 'forecast' | 'segment'")
    language: str = "tr"


class NarrativeResponse(BaseModel):
    report_type: str
    content: str
    model_used: str
    tokens_used: int


# ── Pipeline ──

class PipelineStatus(BaseModel):
    last_run: Optional[datetime] = None
    status: str
    records_processed: Optional[dict] = None


# ── Predict ──

class AnomalyPredictRequest(BaseModel):
    net_total: float
    num_lines: int
    avg_line_value: float
    hour_of_day: int = Field(ge=0, le=23)
    day_of_week: int = Field(ge=0, le=6)


class AnomalyPredictResponse(BaseModel):
    is_anomaly: bool
    anomaly_score: float
    risk_level: str
