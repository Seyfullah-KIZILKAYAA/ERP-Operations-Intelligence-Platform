"""ETL pipeline tetikleme endpoint'leri."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.api.dependencies import get_db, get_settings
from src.database.repository import Repository
from config.settings import Settings

router = APIRouter()


@router.post("/run-full")
def run_full_etl(settings: Settings = Depends(get_settings)):
    """Tam ETL sync'i tetikle."""
    from src.pipeline.etl_runner import ETLRunner
    runner = ETLRunner(settings)
    results = runner.run_full_sync()
    return {"status": "completed", "mode": "full", "results": results}


@router.post("/run-incremental")
def run_incremental_etl(settings: Settings = Depends(get_settings)):
    """Incremental ETL'i tetikle."""
    from src.pipeline.etl_runner import ETLRunner
    runner = ETLRunner(settings)
    results = runner.run_incremental()
    return {"status": "completed", "mode": "incremental", "results": results}


@router.get("/stats")
def pipeline_stats(db: Session = Depends(get_db)):
    """Veritabanı tablo istatistikleri."""
    repo = Repository(db)
    counts = repo.get_table_counts()
    total = sum(counts.values())
    return {"tables": counts, "total_records": total}
