"""Fixtures compartidas.

Cada prueba usa una base SQLite nueva en un archivo temporal, creada con la migración
de Alembic (no con create_all). La API la recibe sustituyendo get_db con
app.dependency_overrides, sin tocar los endpoints.
"""

from pathlib import Path
from types import SimpleNamespace

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from src.core.database import crear_engine, get_db
from src.core.seguridad import hash_password
from src.main import app
from src.models.orm import Usuario

RAIZ = Path(__file__).resolve().parents[1]
PASSWORD = "secreta123"


def config_alembic(url: str) -> Config:
    cfg = Config(str(RAIZ / "alembic.ini"))
    cfg.set_main_option("script_location", str(RAIZ / "migrations"))
    cfg.set_main_option("sqlalchemy.url", url)
    cfg.attributes["sin_logging"] = True
    return cfg


def conectar(url: str) -> SimpleNamespace:
    engine = crear_engine(url)
    return SimpleNamespace(url=url, engine=engine,
                           Sesion=sessionmaker(bind=engine, autoflush=False, expire_on_commit=False))


def usar_bd(bd: SimpleNamespace) -> None:
    def _get_db():
        db = bd.Sesion()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _get_db


@pytest.fixture
def bd(tmp_path):
    url = f"sqlite:///{tmp_path / 'prueba.db'}"
    command.upgrade(config_alembic(url), "head")
    conexion = conectar(url)
    yield conexion
    conexion.engine.dispose()


@pytest.fixture
def cliente(bd):
    """Cliente sin autenticar."""
    usar_bd(bd)
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def registrar_y_login(cliente, usuario: str, password: str = PASSWORD) -> dict:
    r = cliente.post("/api/registro", json={"usuario": usuario, "password": password})
    assert r.status_code == 201, r.text
    r = cliente.post("/api/token", json={"usuario": usuario, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture
def client(cliente):
    """Cliente autenticado como 'ana' (primer usuario, id = 1). Lo usan las pruebas del Hito 1."""
    cliente.headers.update(registrar_y_login(cliente, "ana"))
    return cliente


@pytest.fixture
def admin_headers(cliente, bd):
    with bd.Sesion() as db:
        db.add(Usuario(usuario="admin", password_hash=hash_password("admin12345"), rol="admin"))
        db.commit()
    r = cliente.post("/api/token", json={"usuario": "admin", "password": "admin12345"})
    assert r.status_code == 200
    assert r.json()["rol"] == "admin"
    return {"Authorization": f"Bearer {r.json()['access_token']}"}
