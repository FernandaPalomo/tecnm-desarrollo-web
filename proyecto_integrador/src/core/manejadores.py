"""Manejadores que convierten cualquier error en el sobre uniforme {"error": {...}}."""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from src.core.excepciones import ErrorAPI

CODIGOS_HTTP = {
    400: "solicitud_invalida",
    401: "no_autenticado",
    403: "prohibido",
    404: "no_encontrado",
    405: "metodo_no_permitido",
    409: "conflicto",
    422: "validacion",
}


def sobre(codigo: str, mensaje: str, detalles: list | None = None) -> dict:
    cuerpo = {"codigo": codigo, "mensaje": mensaje}
    if detalles:
        cuerpo["detalles"] = detalles
    return {"error": cuerpo}


def registrar_manejadores(app: FastAPI) -> None:
    @app.exception_handler(ErrorAPI)
    async def manejar_error_api(_: Request, exc: ErrorAPI):
        return JSONResponse(status_code=exc.status, content=sobre(exc.codigo, exc.mensaje),
                            headers=exc.headers)

    @app.exception_handler(RequestValidationError)
    async def manejar_validacion(_: Request, exc: RequestValidationError):
        detalles = []
        for err in exc.errors():
            loc = [str(p) for p in err.get("loc", []) if p not in ("body", "query", "path")]
            detalles.append({"campo": ".".join(loc) or "cuerpo", "mensaje": err.get("msg", "valor inválido")})
        return JSONResponse(status_code=422,
                            content=sobre("validacion", "Los datos enviados no son válidos", detalles))

    @app.exception_handler(StarletteHTTPException)
    async def manejar_http(_: Request, exc: StarletteHTTPException):
        codigo = CODIGOS_HTTP.get(exc.status_code, "error_http")
        mensaje = exc.detail if isinstance(exc.detail, str) else "Error en la solicitud"
        return JSONResponse(status_code=exc.status_code, content=sobre(codigo, mensaje),
                            headers=getattr(exc, "headers", None))
