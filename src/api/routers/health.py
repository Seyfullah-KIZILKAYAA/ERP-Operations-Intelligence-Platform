"""Sağlık kontrolü endpoint'leri."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from src.api.dependencies import get_db, get_settings
from config.settings import Settings

router = APIRouter()


@router.get("/health")
def health_check():
    return {"status": "healthy", "version": "1.0.0", "service": "ERPO Intelligence API"}


@router.get("/health/db")
def db_health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"database": "connected"}
    except Exception as e:
        return {"database": "error", "detail": str(e)}


@router.get("/health/datasource")
def datasource_health(settings: Settings = Depends(get_settings)):
    from src.adapters.factory import DataSourceFactory
    source = DataSourceFactory.create(settings)
    connected = source.test_connection()
    return {
        "data_source": settings.data_source,
        "connected": connected,
    }
