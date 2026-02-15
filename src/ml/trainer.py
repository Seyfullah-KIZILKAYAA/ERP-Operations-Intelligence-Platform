"""ML model eğitim orkestratörü."""

import logging
from datetime import datetime

from sqlalchemy.orm import Session

from config.settings import Settings
from src.database.repository import Repository
from src.ml.feature_engineering import FeatureEngineer
from src.ml.forecasting import SalesForecaster
from src.ml.anomaly_detection import AnomalyDetector
from src.ml.customer_segmentation import CustomerSegmenter
from src.ml.model_registry import save_model

logger = logging.getLogger(__name__)


class ModelTrainer:
    """Tüm ML modellerini sırayla eğitir ve sonuçları veritabanına kaydeder."""

    def __init__(self, session: Session, settings: Settings = None):
        self.session = session
        self.settings = settings or Settings()
        self.repo = Repository(session)
        self.features = FeatureEngineer(session)

    def train_all(self) -> dict:
        """3 modeli sırayla eğit."""
        logger.info("=" * 60)
        logger.info("ML MODEL EGITIMI BASLIYOR")
        logger.info("=" * 60)

        results = {}
        version = datetime.now().strftime("%Y%m%d_%H%M%S")

        # 1. Prophet — Satış Tahmini
        results["forecasting"] = self._train_forecasting(version)

        # 2. Isolation Forest — Anomali Tespiti
        results["anomaly_detection"] = self._train_anomaly_detection(version)

        # 3. K-Means — Müşteri Segmentasyonu
        results["segmentation"] = self._train_segmentation(version)

        logger.info("=" * 60)
        logger.info("TUM MODELLER EGITILDI")
        for name, r in results.items():
            logger.info("  %s: %s", name, r.get("metrics", {}))
        logger.info("=" * 60)

        return results

    def _train_forecasting(self, version: str) -> dict:
        logger.info("--- Prophet Satis Tahmini ---")
        try:
            data = self.features.get_forecast_features()
            if len(data) < 30:
                logger.warning("Yetersiz veri (%d gun), forecast atlaniyor", len(data))
                return {"status": "skipped", "reason": "insufficient_data"}

            model = SalesForecaster(horizon_days=self.settings.forecast_horizon_days)
            metrics = model.train(data)

            # Tahmin üret ve DB'ye kaydet
            forecast_df = model.predict()
            n_saved = self.repo.save_forecasts(forecast_df, "prophet_sales")

            # Modeli diske kaydet
            path = save_model(model, "forecasting", version)

            # Metadata kaydet
            self.repo.save_model_metadata(
                model_name="prophet_sales",
                version=version,
                metrics=metrics,
                parameters={"horizon_days": self.settings.forecast_horizon_days},
                artifact_path=path,
            )

            return {"status": "success", "metrics": metrics, "forecasts_saved": n_saved}
        except Exception as e:
            logger.error("Forecast egitim hatasi: %s", e)
            return {"status": "error", "error": str(e)}

    def _train_anomaly_detection(self, version: str) -> dict:
        logger.info("--- Isolation Forest Anomali Tespiti ---")
        try:
            data = self.features.get_anomaly_features()
            if len(data) < 50:
                logger.warning("Yetersiz veri (%d kayit), anomaly atlaniyor", len(data))
                return {"status": "skipped", "reason": "insufficient_data"}

            model = AnomalyDetector(contamination=self.settings.anomaly_contamination)
            metrics = model.train(data)

            # Anomalileri tespit et ve DB'ye kaydet
            anomalies = model.predict(data)
            n_saved = self.repo.save_anomalies(anomalies)

            # Kaydet
            path = save_model(model, "anomaly_detection", version)
            self.repo.save_model_metadata(
                model_name="isolation_forest",
                version=version,
                metrics=metrics,
                parameters={"contamination": self.settings.anomaly_contamination},
                artifact_path=path,
            )

            return {"status": "success", "metrics": metrics, "anomalies_saved": n_saved}
        except Exception as e:
            logger.error("Anomaly egitim hatasi: %s", e)
            return {"status": "error", "error": str(e)}

    def _train_segmentation(self, version: str) -> dict:
        logger.info("--- K-Means Musteri Segmentasyonu ---")
        try:
            data = self.features.get_rfm_features()
            if len(data) < 10:
                logger.warning("Yetersiz veri (%d musteri), segmentation atlaniyor", len(data))
                return {"status": "skipped", "reason": "insufficient_data"}

            model = CustomerSegmenter(n_clusters=self.settings.rfm_n_clusters)
            metrics = model.train(data)

            # Segment ata ve DB'ye kaydet
            segments = model.predict(data)
            n_saved = self.repo.save_segments(segments)

            # Kaydet
            path = save_model(model, "segmentation", version)
            self.repo.save_model_metadata(
                model_name="kmeans_rfm",
                version=version,
                metrics=metrics,
                parameters={"n_clusters": self.settings.rfm_n_clusters},
                artifact_path=path,
            )

            return {"status": "success", "metrics": metrics, "segments_saved": n_saved}
        except Exception as e:
            logger.error("Segmentation egitim hatasi: %s", e)
            return {"status": "error", "error": str(e)}
