"""ML modelleri için feature çıkarma."""

import logging
from datetime import date

import pandas as pd
import numpy as np
from sqlalchemy.orm import Session

from src.database.repository import Repository

logger = logging.getLogger(__name__)


class FeatureEngineer:
    def __init__(self, session: Session):
        self.repo = Repository(session)

    def get_forecast_features(self) -> pd.DataFrame:
        """Prophet için günlük gelir zaman serisi."""
        df = self.repo.get_daily_sales_revenue()
        df = df.rename(columns={"invoice_date": "ds", "daily_revenue": "y"})
        df["ds"] = pd.to_datetime(df["ds"])
        df = df.sort_values("ds")
        logger.info("Forecast features: %d gün", len(df))
        return df

    def get_anomaly_features(self) -> pd.DataFrame:
        """Isolation Forest için fatura bazlı feature matrisi."""
        df = self.repo.get_invoice_features_for_anomaly()
        df["invoice_date"] = pd.to_datetime(df["invoice_date"])

        # Saat hesaplama
        df["hour_of_day"] = df["invoice_time"] // 3600

        # Müşteri bazında son faturadan bu yana geçen gün
        df = df.sort_values(["customer_id", "invoice_date"])
        df["days_since_last"] = (
            df.groupby("customer_id")["invoice_date"]
            .diff()
            .dt.days
            .fillna(0)
        )

        # NaN'leri doldur
        df["num_lines"] = df["num_lines"].fillna(1)
        df["avg_line_value"] = df["avg_line_value"].fillna(df["net_total"])

        logger.info("Anomaly features: %d fatura, 6 feature", len(df))
        return df

    def get_rfm_features(self, reference_date: date = None) -> pd.DataFrame:
        """K-Means için RFM metrikleri."""
        reference_date = reference_date or date.today()
        df = self.repo.get_rfm_data(reference_date)

        # Skor hesaplama (1-5 arası quintile)
        for col in ["recency_days", "frequency", "monetary"]:
            try:
                if col == "recency_days":
                    df[f"{col.split('_')[0]}_score"] = pd.qcut(
                        df[col], 5, labels=[5, 4, 3, 2, 1], duplicates="drop"
                    ).astype(int)
                else:
                    label = "frequency" if col == "frequency" else "monetary"
                    df[f"{label}_score"] = pd.qcut(
                        df[col], 5, labels=[1, 2, 3, 4, 5], duplicates="drop"
                    ).astype(int)
            except ValueError:
                # Yeterli benzersiz değer yoksa eşit dağılım
                df[f"{col.split('_')[0]}_score"] = pd.cut(
                    df[col], 5, labels=[1, 2, 3, 4, 5], duplicates="drop"
                ).astype(int)

        df["rfm_score"] = (
            df["recency_score"].astype(str)
            + df["frequency_score"].astype(str)
            + df["monetary_score"].astype(str)
        )

        logger.info("RFM features: %d müşteri", len(df))
        return df
