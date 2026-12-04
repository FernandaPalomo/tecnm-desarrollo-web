"""Errores de dominio y manejadores que producen el sobre uniforme de error."""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

CODIGOS_HTTP = {
    400: "solicitud_invalida",
    401: "no_autenticado",
    403: "prohibido",
    404: "no_encontrado",
    405: "metodo_no_permitido",
    409: "conflicto",
    422: "validacion",
}


class ErrorAPI(Exception):
    """Error de negocio con código HTTP, código corto y mensaje para el cliente."""

    def __init__(self, status: int, codigo: str, mensaje: str, headers: dict | None = None):
        super().__init__(mensaje)
        self.status = status
        self.codigo = codigo
        self.mensaje = mensaje
        self.headers = headers


class NoEncontrado(ErrorAPI):
    def __init__(self, mensaje: str):
        super().__init__(404, "no_encontrado", mensaje)


def _sobre(codigo: str, mensaje: str, detalles: list | None = None) -> dict:
    cuerpo = {"codigo": codigo, "mensaje": mensaje}
    if detalles:
        cuerpo["detalles"] = detalles
    return {"error": cuerpo}


def registrar_manejadores(app: FastAPI) -> None:
    @app.exception_handler(ErrorAPI)
    async def manejar_error_api(_: Request, exc: ErrorAPI):
        return JSONResponse(
            status_code=exc.status,
            content=_sobre(exc.codigo, exc.mensaje),
            headers=exc.headers,
        )

    @app.exception_handler(RequestValidationError)
    async def manejar_validacion(_: Request, exc: RequestValidationError):
        detalles = []
        for err in exc.errors():
            loc = [str(parte) for parte in err.get("loc", []) if parte not in ("body", "query", "path")]
            detalles.append({"campo": ".".join(loc) or "cuerpo", "mensaje": err.get("msg", "valor inválido")})
        return JSONResponse(
            status_code=422,
            content=_sobre("validacion", "Los datos enviados no son válidos", detalles),
        )

    @app.exception_handler(StarletteHTTPException)
    async def manejar_http(_: Request, exc: StarletteHTTPException):
        codigo = CODIGOS_HTTP.get(exc.status_code, "error_http")
        mensaje = exc.detail if isinstance(exc.detail, str) else "Error en la solicitud"
        return JSONResponse(
            status_code=exc.status_code,
            content=_sobre(codigo, mensaje),
            headers=getattr(exc, "headers", None),
        )
