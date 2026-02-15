"""Dashboard KPI ve trend endpoint'leri."""

from datetime import date, timedelta
from decimal import Decimal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from src.api.dependencies import get_db
from src.database.repository import Repository

router = APIRouter()


@router.get("/kpi-summary")
def kpi_summary(db: Session = Depends(get_db)):
    repo = Repository(db)

    total_revenue = repo.get_total_revenue()
    total_orders = repo.get_total_order_count()
    active_customers = repo.get_active_customer_count()
    table_counts = repo.get_table_counts()

    avg_order = total_revenue / max(total_orders, 1)

    # MoM Growth
    today = date.today()
    first_this_month = today.replace(day=1)
    first_last_month = (first_this_month - timedelta(days=1)).replace(day=1)

    this_month_rev = repo.get_total_revenue(start_date=first_this_month)
    last_month_rev = repo.get_total_revenue(
        start_date=first_last_month, end_date=first_this_month - timedelta(days=1)
    )

    mom_growth = None
    if last_month_rev and last_month_rev > 0:
        mom_growth = round(float((this_month_rev - last_month_rev) / last_month_rev * 100), 2)

    return {
        "total_revenue": float(total_revenue),
        "total_orders": total_orders,
        "active_customers": active_customers,
        "avg_order_value": round(float(avg_order), 2),
        "mom_growth_pct": mom_growth,
        "anomaly_count": table_counts.get("anomalies", 0) if "anomalies" in table_counts else 0,
    }


@router.get("/revenue-trend")
def revenue_trend(db: Session = Depends(get_db)):
    repo = Repository(db)
    df = repo.get_monthly_revenue()
    return df.to_dict(orient="records")


@router.get("/top-customers")
def top_customers(limit: int = Query(10, ge=1, le=50), db: Session = Depends(get_db)):
    repo = Repository(db)
    df = repo.get_top_customers_by_revenue(limit=limit)
    return df.to_dict(orient="records")
