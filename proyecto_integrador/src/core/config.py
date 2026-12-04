"""Configuración leída de variables de entorno (o del archivo .env)."""

import secrets

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    entorno: str = "dev"
    database_url: str = "sqlite:///./proyecto.db"
    # Sin valor fijo en el código: si no se define SECRET_KEY se genera una clave aleatoria
    # por proceso (los tokens dejan de valer al reiniciar, aceptable en desarrollo).
    secret_key: str = Field(default_factory=lambda: secrets.token_urlsafe(32))
    jwt_algoritmo: str = "HS256"
    jwt_minutos: int = 30
    # Lista blanca de orígenes para CORS, separada por comas. Nunca "*".
    cors_origenes: str = "http://127.0.0.1:8000,http://localhost:8000,https://app.ejemplo.com"
    # Usuarios que crea el seed (python -m src.seed).
    admin_usuario: str | None = None
    admin_password: str | None = None
    demo_password: str | None = None

    @property
    def lista_cors(self) -> list[str]:
        return [o.strip() for o in self.cors_origenes.split(",") if o.strip() and o.strip() != "*"]


settings = Settings()
