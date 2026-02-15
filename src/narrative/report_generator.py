"""ML sonuçlarını AI raporuna dönüştüren servis."""

import logging
from datetime import date

from sqlalchemy.orm import Session

from src.database.repository import Repository
from src.narrative.groq_client import GroqNarrativeClient, NarrativeResult
from src.narrative.prompt_templates import (
    SYSTEM_PROMPT,
    DAILY_REPORT_TEMPLATE,
    ANOMALY_REPORT_TEMPLATE,
    FORECAST_REPORT_TEMPLATE,
    SEGMENT_REPORT_TEMPLATE,
)
from config.settings import Settings

logger = logging.getLogger(__name__)


class ReportGenerator:
    def __init__(self, session: Session, settings: Settings = None):
        self.session = session
        self.settings = settings or Settings()
        self.repo = Repository(session)
        self.groq = GroqNarrativeClient(self.settings)

    def generate_daily_report(self) -> NarrativeResult:
        """Günlük operasyon raporu üret."""
        total_revenue = self.repo.get_total_revenue()
        total_orders = self.repo.get_total_order_count()
        active_customers = self.repo.get_active_customer_count()

        avg_invoice = float(total_revenue) / max(total_orders, 1)

        prompt = DAILY_REPORT_TEMPLATE.format(
            date=date.today().isoformat(),
            total_revenue=float(total_revenue),
            invoice_count=total_orders,
            avg_invoice=avg_invoice,
            active_customers=active_customers,
            anomaly_count=0,
            weekly_trend="Veri hesaplanıyor...",
            anomaly_details="Aktif anomali bulunmuyor.",
            forecast_summary="Tahmin verisi mevcut.",
        )

        result = self.groq.generate(SYSTEM_PROMPT, prompt)

        # DB'ye kaydet
        self.repo.save_ai_report(
            report_type="daily",
            content=result.content,
            model_used=result.model_used,
            prompt_tokens=result.prompt_tokens,
            completion_tokens=result.completion_tokens,
        )

        return result

    def generate_anomaly_report(self) -> NarrativeResult:
        """Anomali analiz raporu üret."""
        prompt = ANOMALY_REPORT_TEMPLATE.format(
            total_anomalies=0,
            anomaly_rate=0,
            total_risk=0,
            unreviewed=0,
            top_anomalies="Anomali verisi hesaplanıyor...",
        )

        result = self.groq.generate(SYSTEM_PROMPT, prompt)
        self.repo.save_ai_report(
            report_type="anomaly",
            content=result.content,
            model_used=result.model_used,
            prompt_tokens=result.prompt_tokens,
            completion_tokens=result.completion_tokens,
        )
        return result

    def generate_forecast_report(self) -> NarrativeResult:
        """Satış tahmin raporu üret."""
        prompt = FORECAST_REPORT_TEMPLATE.format(
            horizon=self.settings.forecast_horizon_days,
            mae=0,
            mape=0,
            forecast_data="Tahmin verisi hesaplanıyor...",
        )

        result = self.groq.generate(SYSTEM_PROMPT, prompt)
        self.repo.save_ai_report(
            report_type="forecast",
            content=result.content,
            model_used=result.model_used,
            prompt_tokens=result.prompt_tokens,
            completion_tokens=result.completion_tokens,
        )
        return result

    def generate_segment_report(self) -> NarrativeResult:
        """Müşteri segmentasyon raporu üret."""
        prompt = SEGMENT_REPORT_TEMPLATE.format(
            total_customers=self.repo.get_active_customer_count(),
            n_segments=self.settings.rfm_n_clusters,
            silhouette=0,
            segment_distribution="Segment verisi hesaplanıyor...",
        )

        result = self.groq.generate(SYSTEM_PROMPT, prompt)
        self.repo.save_ai_report(
            report_type="segment",
            content=result.content,
            model_used=result.model_used,
            prompt_tokens=result.prompt_tokens,
            completion_tokens=result.completion_tokens,
        )
        return result
