"""Prophet ile satış tahmini modeli."""

import logging
import os

import joblib
import pandas as pd
from prophet import Prophet

from src.ml.base_model import BaseMLModel

logger = logging.getLogger(__name__)


class SalesForecaster(BaseMLModel):
    """Prophet tabanlı günlük gelir tahmini.

    Türk tatillerini ve mevsimselliği otomatik algılar.
    """

    def __init__(self, horizon_days: int = 90):
        self.horizon_days = horizon_days
        self.model = None

    def _turkish_holidays(self) -> pd.DataFrame:
        """Türk resmi tatilleri — Prophet'e özel gün olarak eklenir."""
        holidays = []
        for year in range(2023, 2027):
            holidays.extend([
                {"holiday": "Yilbasi", "ds": f"{year}-01-01", "lower_window": 0, "upper_window": 0},
                {"holiday": "Ulusal_Egemenlik", "ds": f"{year}-04-23", "lower_window": 0, "upper_window": 0},
                {"holiday": "Isci_Bayrami", "ds": f"{year}-05-01", "lower_window": 0, "upper_window": 0},
                {"holiday": "Genclik_Bayrami", "ds": f"{year}-05-19", "lower_window": 0, "upper_window": 0},
                {"holiday": "Zafer_Bayrami", "ds": f"{year}-08-30", "lower_window": 0, "upper_window": 0},
                {"holiday": "Cumhuriyet_Bayrami", "ds": f"{year}-10-29", "lower_window": 0, "upper_window": 0},
            ])
        return pd.DataFrame(holidays)

    def train(self, data: pd.DataFrame) -> dict:
        """Prophet modelini eğit. data: 'ds' ve 'y' sütunları gerekli."""
        logger.info("Prophet modeli eğitiliyor (%d gün veri)...", len(data))

        holidays = self._turkish_holidays()
        self.model = Prophet(
            yearly_seasonality=True,
            weekly_seasonality=True,
            daily_seasonality=False,
            holidays=holidays,
            changepoint_prior_scale=0.05,
        )
        self.model.fit(data)

        # MAE hesaplama (son %20 test)
        split_idx = int(len(data) * 0.8)
        train_df = data.iloc[:split_idx]
        test_df = data.iloc[split_idx:]

        test_model = Prophet(
            yearly_seasonality=True,
            weekly_seasonality=True,
            daily_seasonality=False,
            holidays=holidays,
            changepoint_prior_scale=0.05,
        )
        test_model.fit(train_df)

        test_forecast = test_model.predict(test_df[["ds"]])
        mae = abs(test_df["y"].values - test_forecast["yhat"].values).mean()
        mape = (abs(test_df["y"].values - test_forecast["yhat"].values) / test_df["y"].values.clip(min=1)).mean() * 100

        metrics = {"mae": round(float(mae), 2), "mape": round(float(mape), 2)}
        logger.info("Prophet eğitim tamamlandı. MAE=%.2f, MAPE=%.2f%%", mae, mape)
        return metrics

    def predict(self, data: pd.DataFrame = None) -> pd.DataFrame:
        """Gelecek N gün tahmin et."""
        future = self.model.make_future_dataframe(periods=self.horizon_days)
        forecast = self.model.predict(future)
        result = forecast[["ds", "yhat", "yhat_lower", "yhat_upper"]].tail(self.horizon_days)
        # Negatif tahminleri sıfıra çek
        result["yhat"] = result["yhat"].clip(lower=0)
        result["yhat_lower"] = result["yhat_lower"].clip(lower=0)
        logger.info("%d günlük tahmin üretildi", len(result))
        return result

    def save(self, path: str) -> None:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        joblib.dump(self.model, path)
        logger.info("Prophet modeli kaydedildi: %s", path)

    def load(self, path: str) -> None:
        self.model = joblib.load(path)
        logger.info("Prophet modeli yüklendi: %s", path)
