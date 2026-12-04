"""Inyección de dependencias: los routers reciben repositorios y servicios con Depends.

En las pruebas se reemplazan con app.dependency_overrides sin tocar los endpoints.
"""

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from src.core.excepciones import NoAutenticado
from src.repositories.memoria import CategoriaRepositorio, GastoRepositorio, UsuarioRepositorio
from src.services.auth_servicio import AuthServicio
from src.services.categoria_servicio import CategoriaServicio
from src.services.gasto_servicio import GastoServicio

_usuarios = UsuarioRepositorio()
_categorias = CategoriaRepositorio()
_gastos = GastoRepositorio()

esquema_bearer = HTTPBearer(auto_error=False, description="Pega aquí el access_token de /api/token")


def get_repo_usuarios() -> UsuarioRepositorio:
    return _usuarios


def get_repo_categorias() -> CategoriaRepositorio:
    return _categorias


def get_repo_gastos() -> GastoRepositorio:
    return _gastos


def get_auth_servicio(usuarios=Depends(get_repo_usuarios)) -> AuthServicio:
    return AuthServicio(usuarios)


def get_categoria_servicio(categorias=Depends(get_repo_categorias)) -> CategoriaServicio:
    return CategoriaServicio(categorias)


def get_gasto_servicio(gastos=Depends(get_repo_gastos),
                       categorias=Depends(get_repo_categorias)) -> GastoServicio:
    return GastoServicio(gastos, categorias)


def get_usuario_actual(
    credenciales: HTTPAuthorizationCredentials | None = Depends(esquema_bearer),
    auth: AuthServicio = Depends(get_auth_servicio),
):
    """Sin token o con token inválido → 401 (no 403)."""
    if credenciales is None or credenciales.scheme.lower() != "bearer":
        raise NoAutenticado("Falta el token Bearer")
    return auth.usuario_desde_token(credenciales.credentials)
