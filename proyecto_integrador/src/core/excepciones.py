"""Errores de dominio. No dependen de FastAPI: los usan servicios y repositorios."""


class ErrorAPI(Exception):
    """Error con código HTTP, código corto y mensaje seguro para el cliente."""

    def __init__(self, status: int, codigo: str, mensaje: str, headers: dict | None = None):
        super().__init__(mensaje)
        self.status = status
        self.codigo = codigo
        self.mensaje = mensaje
        self.headers = headers


class NoEncontrado(ErrorAPI):
    def __init__(self, mensaje: str):
        super().__init__(404, "no_encontrado", mensaje)


class NoAutenticado(ErrorAPI):
    def __init__(self, mensaje: str = "Credenciales inválidas o ausentes"):
        super().__init__(401, "no_autenticado", mensaje, headers={"WWW-Authenticate": "Bearer"})


class Prohibido(ErrorAPI):
    def __init__(self, mensaje: str = "No tienes permiso para este recurso"):
        super().__init__(403, "prohibido", mensaje)


class Conflicto(ErrorAPI):
    def __init__(self, mensaje: str):
        super().__init__(409, "conflicto", mensaje)
