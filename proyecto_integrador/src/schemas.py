"""DTOs de entrada y salida (Pydantic v2) del dominio Categoría → Gasto."""

from datetime import date

from pydantic import BaseModel, ConfigDict, Field, field_validator


class CategoriaEntrada(BaseModel):
    """Datos que el cliente envía para crear una categoría."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    nombre: str = Field(min_length=1, max_length=50, examples=["Comida"])


class CategoriaSalida(BaseModel):
    """Categoría tal como la devuelve la API."""

    id: int
    nombre: str
    usuario_id: int
    total: float = Field(description="Suma de todos los gastos de la categoría")


class GastoEntrada(BaseModel):
    """Datos que el cliente envía para registrar un gasto."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    monto: float = Field(gt=0, le=1_000_000, examples=[150.50])
    fecha: date = Field(examples=["2026-11-20"])
    descripcion: str = Field(default="", max_length=200, examples=["Despensa semanal"])

    @field_validator("monto")
    @classmethod
    def redondear_monto(cls, valor: float) -> float:
        return round(valor, 2)

    @field_validator("fecha")
    @classmethod
    def fecha_no_futura(cls, valor: date) -> date:
        if valor > date.today():
            raise ValueError("la fecha no puede ser futura")
        return valor


class GastoSalida(BaseModel):
    """Gasto tal como lo devuelve la API."""

    id: int
    categoria_id: int
    monto: float
    fecha: date
    descripcion: str


class ListaCategorias(BaseModel):
    categorias: list[CategoriaSalida]


class ListaGastos(BaseModel):
    gastos: list[GastoSalida]
    mes: str | None = Field(default=None, description="Mes filtrado (AAAA-MM) o null")
    total: float = Field(description="Suma de los gastos devueltos")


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
