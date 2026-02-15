"""FastAPI uygulama fabrikası."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config.settings import Settings


def create_app(settings: Settings = None) -> FastAPI:
    settings = settings or Settings()

    app = FastAPI(
        title="ERPO - ERP Operations Intelligence Platform",
        description="Logo Tiger/Go ERP entegrasyonlu AI-powered analitik servisi",
        version="1.0.0",
        docs_url="/api/docs",
        redoc_url="/api/redoc",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # State'e settings kaydet
    app.state.settings = settings

    # Router'ları kaydet
    from src.api.routers import health, dashboard, forecasts, anomalies, segments, narrative, pipeline, report_ui
    app.include_router(health.router, prefix="/api/v1", tags=["Health"])
    app.include_router(dashboard.router, prefix="/api/v1/dashboard", tags=["Dashboard"])
    app.include_router(forecasts.router, prefix="/api/v1/forecasts", tags=["Forecasts"])
    app.include_router(anomalies.router, prefix="/api/v1/anomalies", tags=["Anomalies"])
    app.include_router(segments.router, prefix="/api/v1/segments", tags=["Segments"])
    app.include_router(narrative.router, prefix="/api/v1/narrative", tags=["AI Narrative"])
    app.include_router(pipeline.router, prefix="/api/v1/pipeline", tags=["Pipeline"])
    app.include_router(report_ui.router, tags=["Report UI"])

    return app
