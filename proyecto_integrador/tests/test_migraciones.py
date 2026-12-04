"""La migración crea el esquema desde una base vacía y se revierte sin dejar tablas."""

from sqlalchemy import inspect

from alembic import command
from src.core.database import crear_engine
from tests.conftest import config_alembic


def test_upgrade_y_downgrade(tmp_path):
    url = f"sqlite:///{tmp_path / 'migracion.db'}"
    cfg = config_alembic(url)

    command.upgrade(cfg, "head")
    engine = crear_engine(url)
    tablas = set(inspect(engine).get_table_names())
    assert {"usuarios", "categorias", "gastos"} <= tablas
    fks = inspect(engine).get_foreign_keys("gastos")
    assert fks[0]["referred_table"] == "categorias"

    command.downgrade(cfg, "base")
    assert set(inspect(engine).get_table_names()) <= {"alembic_version"}
    engine.dispose()
