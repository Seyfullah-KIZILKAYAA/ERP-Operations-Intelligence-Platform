"""AI Narrative rapor üretimi endpoint'leri."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text

from src.api.dependencies import get_db, get_settings
from config.settings import Settings

router = APIRouter()


@router.post("/daily-report")
def generate_daily_report(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
):
    """Günlük AI operasyon raporu üret."""
    if not settings.groq_api_key:
        raise HTTPException(status_code=400, detail="GROQ_API_KEY tanımlı değil. .env dosyasını kontrol edin.")

    from src.narrative.report_generator import ReportGenerator
    generator = ReportGenerator(db, settings)
    result = generator.generate_daily_report()

    return {
        "report_type": "daily",
        "content": result.content,
        "model_used": result.model_used,
        "tokens_used": result.total_tokens,
    }


@router.post("/anomaly-report")
def generate_anomaly_report(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
):
    """Anomali analiz raporu üret."""
    if not settings.groq_api_key:
        raise HTTPException(status_code=400, detail="GROQ_API_KEY tanımlı değil.")

    from src.narrative.report_generator import ReportGenerator
    generator = ReportGenerator(db, settings)
    result = generator.generate_anomaly_report()

    return {
        "report_type": "anomaly",
        "content": result.content,
        "model_used": result.model_used,
        "tokens_used": result.total_tokens,
    }


@router.post("/forecast-report")
def generate_forecast_report(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
):
    """Satış tahmin raporu üret."""
    if not settings.groq_api_key:
        raise HTTPException(status_code=400, detail="GROQ_API_KEY tanımlı değil.")

    from src.narrative.report_generator import ReportGenerator
    generator = ReportGenerator(db, settings)
    result = generator.generate_forecast_report()

    return {
        "report_type": "forecast",
        "content": result.content,
        "model_used": result.model_used,
        "tokens_used": result.total_tokens,
    }


@router.get("/history")
def report_history(
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Üretilen AI raporlarının geçmişi."""
    result = db.execute(text("""
        SELECT id, report_type, report_date, model_used,
               prompt_tokens, completion_tokens, created_at,
               LEFT(content, 200) as preview
        FROM ai_reports
        ORDER BY created_at DESC
        LIMIT :limit
    """), {"limit": limit})
    return [dict(r._mapping) for r in result]
