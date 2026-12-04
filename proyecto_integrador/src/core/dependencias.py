"""Inyección de dependencias: los routers reciben repositorios y servicios con Depends.

Todos comparten la misma sesión de base de datos durante la petición (get_db).
En las pruebas se reemplaza get_db con app.dependency_overrides sin tocar los endpoints.
"""

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from src.core.database import get_db
from src.core.excepciones import NoAutenticado
from src.repositories.sql import CategoriaRepositorio, GastoRepositorio, UsuarioRepositorio
from src.services.auth_servicio import AuthServicio
from src.services.categoria_servicio import CategoriaServicio
from src.services.gasto_servicio import GastoServicio

esquema_bearer = HTTPBearer(auto_error=False, description="Pega aquí el access_token de /api/token")


def get_repo_usuarios(db: Session = Depends(get_db)) -> UsuarioRepositorio:
    return UsuarioRepositorio(db)


def get_repo_categorias(db: Session = Depends(get_db)) -> CategoriaRepositorio:
    return CategoriaRepositorio(db)


def get_repo_gastos(db: Session = Depends(get_db)) -> GastoRepositorio:
    return GastoRepositorio(db)


def get_auth_servicio(usuarios=Depends(get_repo_usuarios), db: Session = Depends(get_db)) -> AuthServicio:
    return AuthServicio(usuarios, db)


def get_categoria_servicio(categorias=Depends(get_repo_categorias),
                           db: Session = Depends(get_db)) -> CategoriaServicio:
    return CategoriaServicio(categorias, db)


def get_gasto_servicio(gastos=Depends(get_repo_gastos), categorias=Depends(get_repo_categorias),
                       db: Session = Depends(get_db)) -> GastoServicio:
    return GastoServicio(gastos, categorias, db)


def get_usuario_actual(
    credenciales: HTTPAuthorizationCredentials | None = Depends(esquema_bearer),
    auth: AuthServicio = Depends(get_auth_servicio),
):
    """Sin token o con token inválido → 401 (no 403)."""
    if credenciales is None or credenciales.scheme.lower() != "bearer":
        raise NoAutenticado("Falta el token Bearer")
    return auth.usuario_desde_token(credenciales.credentials)
