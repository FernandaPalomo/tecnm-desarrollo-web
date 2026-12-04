from logging.config import fileConfig

from alembic import context

from src.core.config import settings
from src.core.database import Base, crear_engine
import src.models.orm  # noqa: F401  (registra las tablas en Base.metadata)

config = context.config

if config.config_file_name is not None and not config.attributes.get("sin_logging"):
    fileConfig(config.config_file_name, disable_existing_loggers=False)

target_metadata = Base.metadata


def obtener_url() -> str:
    # Las pruebas pasan su propia URL; si no, se usa DATABASE_URL.
    return config.get_main_option("sqlalchemy.url") or settings.database_url


def run_migrations_offline() -> None:
    context.configure(url=obtener_url(), target_metadata=target_metadata, literal_binds=True,
                      render_as_batch=True)
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    engine = crear_engine(obtener_url())
    with engine.connect() as conexion:
        context.configure(connection=conexion, target_metadata=target_metadata, render_as_batch=True)
        with context.begin_transaction():
            context.run_migrations()
    engine.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
