"""Isolation Forest ile anomali tespiti modeli."""

import logging
import os

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

from src.ml.base_model import BaseMLModel

logger = logging.getLogger(__name__)


class AnomalyDetector(BaseMLModel):
    """Isolation Forest tabanlı ERP işlem anomali tespiti.

    Features:
    - net_total: Fatura tutarı
    - num_lines: Fatura satır sayısı
    - avg_line_value: Ortalama satır değeri
    - hour_of_day: İşlem saati
    - day_of_week: Haftanın günü
    - days_since_last: Son faturadan bu yana geçen gün
    """

    FEATURE_COLUMNS = [
        "net_total", "num_lines", "avg_line_value",
        "hour_of_day", "day_of_week", "days_since_last",
    ]

    def __init__(self, contamination: float = 0.05):
        self.contamination = contamination
        self.model = None
        self.scaler = StandardScaler()

    def train(self, data: pd.DataFrame) -> dict:
        logger.info("Isolation Forest eğitiliyor (%d kayıt)...", len(data))

        X = data[self.FEATURE_COLUMNS].fillna(0).values
        X_scaled = self.scaler.fit_transform(X)

        self.model = IsolationForest(
            contamination=self.contamination,
            random_state=42,
            n_estimators=200,
            n_jobs=-1,
        )
        self.model.fit(X_scaled)

        # İstatistikler
        scores = self.model.decision_function(X_scaled)
        predictions = self.model.predict(X_scaled)
        n_anomalies = int((predictions == -1).sum())

        metrics = {
            "n_anomalies": n_anomalies,
            "anomaly_rate": round(n_anomalies / len(data), 4),
            "score_mean": round(float(scores.mean()), 4),
            "score_std": round(float(scores.std()), 4),
            "n_samples": len(data),
        }
        logger.info(
            "Isolation Forest tamamlandı. %d anomali tespit edildi (%%%.1f)",
            n_anomalies, metrics["anomaly_rate"] * 100,
        )
        return metrics

    def predict(self, data: pd.DataFrame = None) -> pd.DataFrame:
        """Anomalileri tespit et ve skoru ile birlikte döndür."""
        X = data[self.FEATURE_COLUMNS].fillna(0).values
        X_scaled = self.scaler.transform(X)

        data = data.copy()
        data["anomaly_score"] = self.model.decision_function(X_scaled)
        data["is_anomaly"] = self.model.predict(X_scaled) == -1

        # Risk seviyesi
        data["risk_level"] = pd.cut(
            data["anomaly_score"],
            bins=[-np.inf, -0.5, -0.2, np.inf],
            labels=["HIGH", "MEDIUM", "LOW"],
        )

        # Anomali tipi tahmini
        data["anomaly_type"] = "normal"
        data.loc[data["is_anomaly"] & (data["net_total"] > data["net_total"].quantile(0.95)), "anomaly_type"] = "unusual_amount"
        data.loc[data["is_anomaly"] & (data["hour_of_day"].isin([0, 1, 2, 3, 4, 5, 22, 23])), "anomaly_type"] = "off_hours"
        data.loc[data["is_anomaly"] & (data["days_since_last"] < 1), "anomaly_type"] = "high_frequency"

        anomalies = data[data["is_anomaly"]].sort_values("anomaly_score")
        logger.info("%d anomali tespit edildi", len(anomalies))
        return anomalies

    def predict_single(self, features: dict) -> dict:
        """Tek bir işlem için anomali skoru hesapla."""
        X = np.array([[features.get(col, 0) for col in self.FEATURE_COLUMNS]])
        X_scaled = self.scaler.transform(X)
        score = float(self.model.decision_function(X_scaled)[0])
        is_anomaly = bool(self.model.predict(X_scaled)[0] == -1)

        if score < -0.5:
            risk = "HIGH"
        elif score < -0.2:
            risk = "MEDIUM"
        else:
            risk = "LOW"

        return {"is_anomaly": is_anomaly, "anomaly_score": round(score, 4), "risk_level": risk}

    def save(self, path: str) -> None:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        joblib.dump({"model": self.model, "scaler": self.scaler}, path)
        logger.info("Anomaly detector kaydedildi: %s", path)

    def load(self, path: str) -> None:
        data = joblib.load(path)
        self.model = data["model"]
        self.scaler = data["scaler"]
        logger.info("Anomaly detector yüklendi: %s", path)
