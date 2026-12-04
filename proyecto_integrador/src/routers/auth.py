"""Rutas de registro y login. Solo reciben HTTP y delegan en AuthServicio."""

from fastapi import APIRouter, Depends, status

from src.core.dependencias import get_auth_servicio
from src.routers.respuestas import ERR_401, ERR_409, ERR_422
from src.schemas.usuario import LoginEntrada, RegistroEntrada, TokenSalida, UsuarioSalida
from src.services.auth_servicio import AuthServicio

router = APIRouter(prefix="/api", tags=["autenticación"])


@router.post("/registro", response_model=UsuarioSalida, status_code=status.HTTP_201_CREATED,
             summary="Crea una cuenta (rol user)", responses={**ERR_409, **ERR_422})
def registro(datos: RegistroEntrada, auth: AuthServicio = Depends(get_auth_servicio)):
    return auth.registrar(datos)


@router.post("/token", response_model=TokenSalida, summary="Inicia sesión y devuelve un JWT",
             responses={**ERR_401, **ERR_422})
def token(datos: LoginEntrada, auth: AuthServicio = Depends(get_auth_servicio)):
    return auth.login(datos)
