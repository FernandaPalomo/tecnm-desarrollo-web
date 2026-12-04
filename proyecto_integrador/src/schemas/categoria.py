from pydantic import BaseModel, ConfigDict, Field


class CategoriaEntrada(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    nombre: str = Field(min_length=1, max_length=50, examples=["Comida"])


class CategoriaSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    usuario_id: int
    total: float = Field(description="Suma de todos los gastos de la categoría")


class ListaCategorias(BaseModel):
    categorias: list[CategoriaSalida]
