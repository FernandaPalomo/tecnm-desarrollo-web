"""Hash de contraseñas (bcrypt) y tokens JWT firmados con expiración."""

from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from src.core.config import settings
from src.core.excepciones import NoAutenticado


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verificar_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except ValueError:
        return False


# Hash de relleno: se verifica contra él cuando el usuario no existe, para que la respuesta
# tarde lo mismo y no revele qué nombres de usuario están registrados.
HASH_RELLENO = hash_password("relleno-para-tiempo-constante")


def crear_token(usuario_id: int, rol: str) -> str:
    ahora = datetime.now(timezone.utc)
    payload = {
        "sub": str(usuario_id),
        "rol": rol,
        "iat": ahora,
        "exp": ahora + timedelta(minutes=settings.jwt_minutos),
    }
    return jwt.encode(payload, settings.secret_key, algorithm=settings.jwt_algoritmo)


def decodificar_token(token: str) -> dict:
    try:
        return jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.jwt_algoritmo],
            options={"require": ["sub", "exp"]},
        )
    except jwt.ExpiredSignatureError as exc:
        raise NoAutenticado("El token expiró") from exc
    except jwt.PyJWTError as exc:
        raise NoAutenticado("Token inválido") from exc
