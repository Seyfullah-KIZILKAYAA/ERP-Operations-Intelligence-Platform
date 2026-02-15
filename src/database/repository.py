"""Veri erişim katmanı — CRUD ve analitik sorgular."""

import logging
from datetime import date, timedelta
from decimal import Decimal

import pandas as pd
from sqlalchemy import func, text
from sqlalchemy.orm import Session

from src.domain.models import (
    Customer, Item, Order, OrderLine,
    Invoice, InvoiceLine, Dispatch, StockMovement,
    CustomerTransaction, CashTransaction, BankTransaction,
    Forecast, Anomaly, CustomerSegment, ModelMetadata, AiReport,
)

logger = logging.getLogger(__name__)


class Repository:
    """Veritabanı erişim sınıfı."""

    def __init__(self, session: Session):
        self.session = session

    # ── Müşteri Sorguları ──

    def get_active_customer_count(self) -> int:
        return self.session.query(func.count(Customer.id)).filter(
            Customer.is_active == True
        ).scalar() or 0

    def get_top_customers_by_revenue(self, limit: int = 10) -> pd.DataFrame:
        query = text("""
            SELECT c.id, c.title, c.city,
                   COALESCE(SUM(i.net_total), 0) as total_revenue,
                   COUNT(i.id) as invoice_count
            FROM erp_customers c
            LEFT JOIN erp_invoices i ON c.id = i.customer_id
                AND i.transaction_type IN (2, 3)
                AND i.is_cancelled = false
            WHERE c.is_active = true
            GROUP BY c.id, c.title, c.city
            ORDER BY total_revenue DESC
            LIMIT :limit
        """)
        return pd.read_sql(query, self.session.bind, params={"limit": limit})

    # ── Gelir Sorguları ──

    def get_total_revenue(self, start_date: date = None, end_date: date = None) -> Decimal:
        q = self.session.query(func.coalesce(func.sum(Invoice.net_total), 0)).filter(
            Invoice.transaction_type.in_([2, 3]),
            Invoice.is_cancelled == False,
        )
        if start_date:
            q = q.filter(Invoice.invoice_date >= start_date)
        if end_date:
            q = q.filter(Invoice.invoice_date <= end_date)
        return q.scalar()

    def get_daily_sales_revenue(self) -> pd.DataFrame:
        query = text("""
            SELECT invoice_date, SUM(net_total) as daily_revenue
            FROM erp_invoices
            WHERE transaction_type IN (2, 3) AND is_cancelled = false
            GROUP BY invoice_date
            ORDER BY invoice_date
        """)
        return pd.read_sql(query, self.session.bind)

    def get_monthly_revenue(self) -> pd.DataFrame:
        query = text("""
            SELECT DATE_TRUNC('month', invoice_date) as month,
                   SUM(net_total) as revenue,
                   COUNT(*) as invoice_count
            FROM erp_invoices
            WHERE transaction_type IN (2, 3) AND is_cancelled = false
            GROUP BY DATE_TRUNC('month', invoice_date)
            ORDER BY month
        """)
        return pd.read_sql(query, self.session.bind)

    # ── Sipariş Sorguları ──

    def get_total_order_count(self, start_date: date = None, end_date: date = None) -> int:
        q = self.session.query(func.count(Order.id)).filter(
            Order.is_cancelled == False,
        )
        if start_date:
            q = q.filter(Order.order_date >= start_date)
        if end_date:
            q = q.filter(Order.order_date <= end_date)
        return q.scalar() or 0

    # ── RFM Sorgusu (ML için) ──

    def get_rfm_data(self, reference_date: date = None) -> pd.DataFrame:
        reference_date = reference_date or date.today()
        query = text("""
            SELECT
                customer_id,
                :ref_date - MAX(invoice_date)::date AS recency_days,
                COUNT(DISTINCT id) AS frequency,
                COALESCE(SUM(net_total), 0) AS monetary
            FROM erp_invoices
            WHERE transaction_type IN (2, 3)
              AND is_cancelled = false
            GROUP BY customer_id
        """)
        return pd.read_sql(query, self.session.bind, params={"ref_date": reference_date})

    # ── Anomali Feature Sorgusu ──

    def get_invoice_features_for_anomaly(self) -> pd.DataFrame:
        query = text("""
            SELECT
                i.id as invoice_id,
                i.invoice_date,
                i.net_total,
                i.invoice_time,
                i.customer_id,
                COUNT(il.id) as num_lines,
                AVG(il.net_total) as avg_line_value,
                EXTRACT(DOW FROM i.invoice_date) as day_of_week
            FROM erp_invoices i
            LEFT JOIN erp_invoice_lines il ON i.id = il.invoice_id
            WHERE i.is_cancelled = false
            GROUP BY i.id, i.invoice_date, i.net_total, i.invoice_time, i.customer_id
            ORDER BY i.invoice_date
        """)
        return pd.read_sql(query, self.session.bind)

    # ── ML Sonuç Kaydetme ──

    def save_forecasts(self, df: pd.DataFrame, model_name: str) -> int:
        self.session.query(Forecast).filter(Forecast.model_name == model_name).delete()
        records = []
        for _, row in df.iterrows():
            records.append(Forecast(
                model_name=model_name,
                forecast_date=row["ds"],
                metric_name="daily_revenue",
                predicted_value=row["yhat"],
                lower_bound=row.get("yhat_lower"),
                upper_bound=row.get("yhat_upper"),
            ))
        self.session.add_all(records)
        self.session.flush()
        return len(records)

    def save_anomalies(self, df: pd.DataFrame) -> int:
        self.session.query(Anomaly).delete()
        records = []
        for _, row in df.iterrows():
            records.append(Anomaly(
                entity_type="invoice",
                entity_id=int(row["invoice_id"]),
                anomaly_score=float(row["anomaly_score"]),
                anomaly_type=row.get("anomaly_type", "unknown"),
            ))
        self.session.add_all(records)
        self.session.flush()
        return len(records)

    def save_segments(self, df: pd.DataFrame) -> int:
        self.session.query(CustomerSegment).delete()
        records = []
        for _, row in df.iterrows():
            records.append(CustomerSegment(
                customer_id=int(row["customer_id"]),
                segment_id=int(row["segment_id"]),
                segment_label=row["segment_label"],
                recency_score=int(row.get("recency_score", 0)),
                frequency_score=int(row.get("frequency_score", 0)),
                monetary_score=int(row.get("monetary_score", 0)),
                rfm_score=str(row.get("rfm_score", "")),
                recency_days=int(row.get("recency_days", 0)),
                frequency_count=int(row.get("frequency", 0)),
                monetary_total=row.get("monetary", 0),
            ))
        self.session.add_all(records)
        self.session.flush()
        return len(records)

    def save_model_metadata(self, model_name: str, version: str,
                            metrics: dict, parameters: dict, artifact_path: str) -> None:
        # Önceki aktif modeli pasifleştir
        self.session.query(ModelMetadata).filter(
            ModelMetadata.model_name == model_name,
            ModelMetadata.is_active == True,
        ).update({"is_active": False})

        meta = ModelMetadata(
            model_name=model_name,
            version=version,
            metrics=metrics,
            parameters=parameters,
            artifact_path=artifact_path,
            is_active=True,
        )
        self.session.add(meta)
        self.session.flush()

    def save_ai_report(self, report_type: str, content: str,
                       model_used: str, prompt_tokens: int, completion_tokens: int) -> int:
        report = AiReport(
            report_type=report_type,
            report_date=date.today(),
            content=content,
            model_used=model_used,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
        )
        self.session.add(report)
        self.session.flush()
        return report.id

    # ── Genel ──

    def get_table_counts(self) -> dict:
        tables = [
            ("customers", Customer), ("items", Item),
            ("orders", Order), ("order_lines", OrderLine),
            ("invoices", Invoice), ("invoice_lines", InvoiceLine),
            ("dispatches", Dispatch), ("stock_movements", StockMovement),
            ("customer_transactions", CustomerTransaction),
            ("cash_transactions", CashTransaction),
            ("bank_transactions", BankTransaction),
        ]
        return {
            name: self.session.query(func.count(model.id)).scalar() or 0
            for name, model in tables
        }
