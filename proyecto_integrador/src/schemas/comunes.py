from pydantic import BaseModel


class DetalleError(BaseModel):
    campo: str
    mensaje: str


class CuerpoError(BaseModel):
    codigo: str
    mensaje: str
    detalles: list[DetalleError] | None = None


class ErrorRespuesta(BaseModel):
    """Sobre uniforme de error: {"error": {"codigo": ..., "mensaje": ...}}."""

    error: CuerpoError
