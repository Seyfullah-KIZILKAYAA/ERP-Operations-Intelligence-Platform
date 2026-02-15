"""SQLAlchemy engine ve session yönetimi."""

from contextlib import contextmanager
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from config.settings import Settings

_engine = None
_SessionFactory = None


def get_engine(settings: Settings = None):
    """Singleton engine döndür."""
    global _engine
    if _engine is None:
        settings = settings or Settings()
        _engine = create_engine(
            settings.database_url,
            pool_size=5,
            max_overflow=10,
            pool_pre_ping=True,
            echo=settings.debug,
        )
    return _engine


def get_session_factory(settings: Settings = None) -> sessionmaker:
    """Singleton session factory döndür."""
    global _SessionFactory
    if _SessionFactory is None:
        engine = get_engine(settings)
        _SessionFactory = sessionmaker(bind=engine, expire_on_commit=False)
    return _SessionFactory


@contextmanager
def get_session(settings: Settings = None):
    """Context manager ile session yönetimi. Otomatik commit/rollback."""
    factory = get_session_factory(settings)
    session: Session = factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def create_all_tables(settings: Settings = None) -> None:
    """Tüm tabloları veritabanında oluştur (development için)."""
    from src.domain.models import Base
    engine = get_engine(settings)
    Base.metadata.create_all(engine)


def drop_all_tables(settings: Settings = None) -> None:
    """Tüm tabloları sil (dikkatli kullan)."""
    from src.domain.models import Base
    engine = get_engine(settings)
    Base.metadata.drop_all(engine)
