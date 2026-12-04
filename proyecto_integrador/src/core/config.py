"""Configuración leída de variables de entorno (o del archivo .env)."""

import secrets

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    entorno: str = "dev"
    # Sin valor fijo en el código: si no se define SECRET_KEY se genera una clave aleatoria
    # por proceso (los tokens dejan de valer al reiniciar, lo cual es aceptable en desarrollo).
    secret_key: str = Field(default_factory=lambda: secrets.token_urlsafe(32))
    jwt_algoritmo: str = "HS256"
    jwt_minutos: int = 30
    # Administrador inicial opcional (solo se crea si ambas variables existen).
    admin_usuario: str | None = None
    admin_password: str | None = None


settings = Settings()
