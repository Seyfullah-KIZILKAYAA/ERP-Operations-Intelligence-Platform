"""Müşteri segmentasyonu endpoint'leri."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text

from src.api.dependencies import get_db, get_settings
from config.settings import Settings

router = APIRouter()


@router.get("/overview")
def segment_overview(db: Session = Depends(get_db)):
    """Segment bazında özet istatistikler."""
    result = db.execute(text("""
        SELECT
            segment_id, segment_label,
            COUNT(*) as customer_count,
            AVG(recency_days) as avg_recency,
            AVG(frequency_count) as avg_frequency,
            AVG(monetary_total) as avg_monetary
        FROM ml_customer_segments
        GROUP BY segment_id, segment_label
        ORDER BY segment_id
    """))
    return [dict(r._mapping) for r in result]


@router.get("/{segment_id}")
def segment_customers(
    segment_id: int,
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db),
):
    """Belirli bir segmentteki müşterileri listele."""
    result = db.execute(text("""
        SELECT s.customer_id, c.title as customer_title, c.city,
               s.segment_label, s.rfm_score,
               s.recency_days, s.frequency_count, s.monetary_total
        FROM ml_customer_segments s
        JOIN erp_customers c ON s.customer_id = c.id
        WHERE s.segment_id = :segment_id
        ORDER BY s.monetary_total DESC
        LIMIT :limit
    """), {"segment_id": segment_id, "limit": limit})
    return [dict(r._mapping) for r in result]


@router.get("/customer/{customer_id}")
def customer_segment(customer_id: int, db: Session = Depends(get_db)):
    """Belirli bir müşterinin segment bilgisi."""
    result = db.execute(text("""
        SELECT s.*, c.title as customer_title, c.city
        FROM ml_customer_segments s
        JOIN erp_customers c ON s.customer_id = c.id
        WHERE s.customer_id = :customer_id
    """), {"customer_id": customer_id})
    row = result.fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Müşteri segmenti bulunamadı.")
    return dict(row._mapping)


@router.post("/recalculate")
def recalculate_segments(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
):
    """Segmentasyonu yeniden hesapla."""
    from src.ml.trainer import ModelTrainer
    trainer = ModelTrainer(db, settings)
    result = trainer._train_segmentation(version="api")
    return result
