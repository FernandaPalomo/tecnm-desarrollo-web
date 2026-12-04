"""MisFinanzas · API del Proyecto Integrador (Hito 1: contrato y mock en memoria).

En este hito se usa un usuario fijo (usuario_id = 1); la autenticación real llega en el Hito 2.
"""

from fastapi import FastAPI, Path, Query, Response, status

from src.almacen import almacen
from src.errores import NoEncontrado, registrar_manejadores
from src.schemas import (
    CategoriaEntrada,
    CategoriaSalida,
    ErrorRespuesta,
    GastoEntrada,
    GastoSalida,
    ListaCategorias,
    ListaGastos,
)

USUARIO_FIJO = 1
PATRON_MES = r"^\d{4}-(0[1-9]|1[0-2])$"

app = FastAPI(
    title="MisFinanzas API",
    version="0.1.0",
    description=(
        "Gestor de finanzas personales: cada persona organiza sus **gastos** dentro de "
        "**categorías** y consulta el total por mes.\n\n"
        "Proyecto Integrador · Desarrollo de Aplicaciones Web (DAB-2201) · "
        "Fernanda de Jesus Pat Palomo (23531112)."
    ),
)
registrar_manejadores(app)

ERR_404 = {404: {"model": ErrorRespuesta, "description": "Recurso no encontrado"}}
ERR_422 = {422: {"model": ErrorRespuesta, "description": "Datos inválidos"}}


def _categoria_salida(categoria: dict) -> CategoriaSalida:
    return CategoriaSalida(**categoria, total=almacen.total_categoria(categoria["id"]))


def _categoria_o_404(categoria_id: int) -> dict:
    categoria = almacen.obtener_categoria(categoria_id)
    if categoria is None or categoria["usuario_id"] != USUARIO_FIJO:
        raise NoEncontrado(f"La categoría {categoria_id} no existe")
    return categoria


@app.get("/health", tags=["sistema"], summary="Estado del servicio")
def health() -> dict:
    return {"status": "ok"}


@app.get("/api/categorias", response_model=ListaCategorias, tags=["categorías"],
         summary="Lista las categorías del usuario")
def listar_categorias():
    categorias = almacen.listar_categorias(USUARIO_FIJO)
    return {"categorias": [_categoria_salida(c) for c in categorias]}


@app.post("/api/categorias", response_model=CategoriaSalida, status_code=status.HTTP_201_CREATED,
          tags=["categorías"], summary="Crea una categoría", responses=ERR_422)
def crear_categoria(datos: CategoriaEntrada):
    categoria = almacen.crear_categoria(datos.nombre, USUARIO_FIJO)
    return _categoria_salida(categoria)


@app.get("/api/categorias/{categoria_id}/gastos", response_model=ListaGastos, tags=["gastos"],
         summary="Lista los gastos de una categoría (filtro opcional por mes)",
         responses={**ERR_404, **ERR_422})
def listar_gastos(
    categoria_id: int = Path(ge=1),
    mes: str | None = Query(default=None, pattern=PATRON_MES, description="Formato AAAA-MM",
                            examples=["2026-11"]),
):
    _categoria_o_404(categoria_id)
    gastos = almacen.listar_gastos(categoria_id, mes)
    total = round(sum(g["monto"] for g in gastos), 2)
    return {"gastos": gastos, "mes": mes, "total": total}


@app.post("/api/categorias/{categoria_id}/gastos", response_model=GastoSalida,
          status_code=status.HTTP_201_CREATED, tags=["gastos"], summary="Registra un gasto",
          responses={**ERR_404, **ERR_422})
def crear_gasto(datos: GastoEntrada, categoria_id: int = Path(ge=1)):
    _categoria_o_404(categoria_id)
    return almacen.crear_gasto(categoria_id, datos.monto, datos.fecha, datos.descripcion)


@app.get("/api/gastos/{gasto_id}", response_model=GastoSalida, tags=["gastos"],
         summary="Consulta un gasto", responses=ERR_404)
def obtener_gasto(gasto_id: int = Path(ge=1)):
    gasto = almacen.obtener_gasto(gasto_id)
    if gasto is None:
        raise NoEncontrado(f"El gasto {gasto_id} no existe")
    return gasto


@app.delete("/api/gastos/{gasto_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["gastos"],
            summary="Elimina un gasto", responses=ERR_404)
def eliminar_gasto(gasto_id: int = Path(ge=1)):
    if not almacen.eliminar_gasto(gasto_id):
        raise NoEncontrado(f"El gasto {gasto_id} no existe")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
