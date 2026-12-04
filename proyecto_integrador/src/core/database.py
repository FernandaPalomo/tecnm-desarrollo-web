"""Conexión a la base de datos, sesión por petición y transacciones."""

from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from src.core.config import settings


class Base(DeclarativeBase):
    pass


def crear_engine(url: str) -> Engine:
    es_sqlite = url.startswith("sqlite")
    engine = create_engine(url, connect_args={"check_same_thread": False} if es_sqlite else {})
    if es_sqlite:
        @event.listens_for(engine, "connect")
        def _activar_llaves_foraneas(conexion, _):
            cursor = conexion.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()
    return engine


engine = crear_engine(settings.database_url)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_db() -> Iterator[Session]:
    """Una sesión por petición; se cierra siempre al terminar."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@contextmanager
def transaccion(db: Session) -> Iterator[None]:
    """Todo o nada: confirma si el bloque termina bien y revierte si algo falla."""
    try:
        yield
        db.commit()
    except Exception:
        db.rollback()
        raise
