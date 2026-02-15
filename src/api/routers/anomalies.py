"""Anomali tespiti endpoint'leri."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text

from src.api.dependencies import get_db, get_settings
from src.domain.schemas import AnomalyPredictRequest, AnomalyPredictResponse
from config.settings import Settings

router = APIRouter()


@router.get("/recent")
def get_recent_anomalies(
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db),
):
    """Son tespit edilen anomalileri listele."""
    result = db.execute(text("""
        SELECT a.id, a.entity_type, a.entity_id, a.anomaly_score,
               a.anomaly_type, a.description, a.detected_at, a.is_reviewed
        FROM ml_anomalies a
        ORDER BY a.anomaly_score ASC
        LIMIT :limit
    """), {"limit": limit})
    return [dict(r._mapping) for r in result]


@router.get("/stats")
def anomaly_stats(db: Session = Depends(get_db)):
    """Anomali istatistikleri."""
    result = db.execute(text("""
        SELECT
            COUNT(*) as total_anomalies,
            COUNT(*) FILTER (WHERE NOT is_reviewed) as unreviewed_count,
            AVG(anomaly_score) as avg_score,
            MIN(anomaly_score) as min_score
        FROM ml_anomalies
    """))
    row = result.fetchone()
    if row:
        return dict(row._mapping)
    return {"total_anomalies": 0, "unreviewed_count": 0}


@router.post("/detect")
def run_anomaly_detection(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
):
    """Anomali tespitini yeniden çalıştır."""
    from src.ml.trainer import ModelTrainer
    trainer = ModelTrainer(db, settings)
    result = trainer._train_anomaly_detection(version="api")
    return result


@router.post("/predict", response_model=AnomalyPredictResponse)
def predict_anomaly(request: AnomalyPredictRequest):
    """Tek bir işlem için canlı anomali skoru hesapla."""
    from src.ml.anomaly_detection import AnomalyDetector
    from src.ml.model_registry import load_model

    detector = AnomalyDetector()
    if not load_model(detector, "anomaly_detection"):
        raise HTTPException(status_code=404, detail="Eğitilmiş model bulunamadı.")

    result = detector.predict_single({
        "net_total": request.net_total,
        "num_lines": request.num_lines,
        "avg_line_value": request.avg_line_value,
        "hour_of_day": request.hour_of_day,
        "day_of_week": request.day_of_week,
        "days_since_last": 0,
    })
    return result


@router.patch("/{anomaly_id}/review")
def review_anomaly(anomaly_id: int, db: Session = Depends(get_db)):
    """Anomaliyi incelenmiş olarak işaretle."""
    db.execute(
        text("UPDATE ml_anomalies SET is_reviewed = true WHERE id = :id"),
        {"id": anomaly_id},
    )
    return {"status": "reviewed", "anomaly_id": anomaly_id}
