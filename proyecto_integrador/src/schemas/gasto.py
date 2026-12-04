from datetime import date

from pydantic import BaseModel, ConfigDict, Field, field_validator


class GastoEntrada(BaseModel):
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
    model_config = ConfigDict(from_attributes=True)

    id: int
    categoria_id: int
    monto: float
    fecha: date
    descripcion: str


class ListaGastos(BaseModel):
    gastos: list[GastoSalida]
    mes: str | None = Field(default=None, description="Mes filtrado (AAAA-MM) o null")
    total: float = Field(description="Suma de los gastos devueltos")
