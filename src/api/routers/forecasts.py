"""Satış tahmini endpoint'leri."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text

from src.api.dependencies import get_db, get_settings
from config.settings import Settings

router = APIRouter()


@router.get("/revenue")
def get_revenue_forecast(db: Session = Depends(get_db)):
    """Mevcut tahmin sonuçlarını getir."""
    result = db.execute(text("""
        SELECT forecast_date, predicted_value, lower_bound, upper_bound
        FROM ml_forecasts
        WHERE model_name = 'prophet_sales'
        ORDER BY forecast_date
    """))
    rows = [dict(r._mapping) for r in result]
    if not rows:
        raise HTTPException(status_code=404, detail="Henüz tahmin sonucu yok. /forecasts/train ile eğitin.")
    return {"model": "prophet_sales", "forecasts": rows}


@router.post("/train")
def train_forecast(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
):
    """Prophet modelini yeniden eğit."""
    from src.ml.trainer import ModelTrainer
    trainer = ModelTrainer(db, settings)
    result = trainer._train_forecasting(version="api")
    return result


@router.get("/model-info")
def forecast_model_info(db: Session = Depends(get_db)):
    """Aktif forecast modeli bilgisi."""
    result = db.execute(text("""
        SELECT model_name, version, trained_at, metrics, parameters
        FROM ml_model_metadata
        WHERE model_name = 'prophet_sales' AND is_active = true
        ORDER BY trained_at DESC LIMIT 1
    """))
    row = result.fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Eğitilmiş model bulunamadı.")
    return dict(row._mapping)
