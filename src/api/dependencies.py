"""FastAPI dependency injection."""

from typing import Generator

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from config.settings import Settings
from src.database.engine import get_session_factory


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_db(settings: Settings = Depends(get_settings)) -> Generator[Session, None, None]:
    factory = get_session_factory(settings)
    session = factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
