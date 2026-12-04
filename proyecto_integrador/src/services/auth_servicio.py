"""Reglas de registro, login y resolución del usuario a partir del token."""

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.core.database import transaccion
from src.core.excepciones import Conflicto, NoAutenticado
from src.core.seguridad import HASH_RELLENO, crear_token, decodificar_token, hash_password, verificar_password
from src.repositories.sql import UsuarioRepositorio
from src.schemas.usuario import LoginEntrada, RegistroEntrada


class AuthServicio:
    def __init__(self, usuarios: UsuarioRepositorio, db: Session) -> None:
        self.usuarios = usuarios
        self.db = db

    def registrar(self, datos: RegistroEntrada, rol: str = "user"):
        if self.usuarios.obtener_por_nombre(datos.usuario) is not None:
            raise Conflicto(f"El usuario '{datos.usuario}' ya existe")
        try:
            with transaccion(self.db):
                return self.usuarios.crear(datos.usuario, hash_password(datos.password), rol)
        except IntegrityError as exc:  # dos registros simultáneos con el mismo nombre
            raise Conflicto(f"El usuario '{datos.usuario}' ya existe") from exc

    def login(self, datos: LoginEntrada) -> dict:
        usuario = self.usuarios.obtener_por_nombre(datos.usuario)
        hash_guardado = usuario.password_hash if usuario else HASH_RELLENO
        if not verificar_password(datos.password, hash_guardado) or usuario is None:
            raise NoAutenticado("Usuario o contraseña incorrectos")
        return {"access_token": crear_token(usuario.id, usuario.rol), "token_type": "bearer",
                "rol": usuario.rol}

    def usuario_desde_token(self, token: str):
        payload = decodificar_token(token)
        try:
            usuario_id = int(payload["sub"])
        except (TypeError, ValueError) as exc:
            raise NoAutenticado("Token inválido") from exc
        usuario = self.usuarios.obtener(usuario_id)
        if usuario is None:
            raise NoAutenticado("El usuario del token ya no existe")
        return usuario
