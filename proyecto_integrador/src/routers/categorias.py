"""Rutas de categorías y de los gastos anidados en una categoría."""

from fastapi import APIRouter, Depends, Path, Query, status

from src.core.dependencias import get_categoria_servicio, get_gasto_servicio, get_usuario_actual
from src.routers.respuestas import ERR_401, ERR_403, ERR_404, ERR_422
from src.schemas.categoria import CategoriaEntrada, CategoriaSalida, ListaCategorias
from src.schemas.gasto import GastoEntrada, GastoSalida, ListaGastos
from src.services.categoria_servicio import CategoriaServicio
from src.services.gasto_servicio import GastoServicio

PATRON_MES = r"^\d{4}-(0[1-9]|1[0-2])$"

router = APIRouter(prefix="/api/categorias", responses=ERR_401)


@router.get("", response_model=ListaCategorias, tags=["categorías"],
            summary="Lista mis categorías (el admin ve todas)")
def listar_categorias(usuario=Depends(get_usuario_actual),
                      servicio: CategoriaServicio = Depends(get_categoria_servicio)):
    return {"categorias": servicio.listar(usuario)}


@router.get("/buscar", response_model=ListaCategorias, tags=["categorías"],
            summary="Busca mis categorías por nombre (consulta parametrizada)", responses=ERR_422)
def buscar_categorias(
    texto: str = Query(min_length=1, max_length=50, examples=["com"]),
    usuario=Depends(get_usuario_actual),
    servicio: CategoriaServicio = Depends(get_categoria_servicio),
):
    return {"categorias": servicio.buscar(texto, usuario)}


@router.post("", response_model=CategoriaSalida, status_code=status.HTTP_201_CREATED,
             tags=["categorías"], summary="Crea una categoría", responses=ERR_422)
def crear_categoria(datos: CategoriaEntrada, usuario=Depends(get_usuario_actual),
                    servicio: CategoriaServicio = Depends(get_categoria_servicio)):
    return servicio.crear(datos, usuario)


@router.get("/{categoria_id}/gastos", response_model=ListaGastos, tags=["gastos"],
            summary="Lista los gastos de una categoría y su total (filtro opcional por mes)",
            responses={**ERR_403, **ERR_404, **ERR_422})
def listar_gastos(
    categoria_id: int = Path(ge=1),
    mes: str | None = Query(default=None, pattern=PATRON_MES, description="Formato AAAA-MM",
                            examples=["2026-11"]),
    usuario=Depends(get_usuario_actual),
    servicio: GastoServicio = Depends(get_gasto_servicio),
):
    return servicio.listar(categoria_id, mes, usuario)


@router.post("/{categoria_id}/gastos", response_model=GastoSalida,
             status_code=status.HTTP_201_CREATED, tags=["gastos"], summary="Registra un gasto",
             responses={**ERR_403, **ERR_404, **ERR_422})
def crear_gasto(datos: GastoEntrada, categoria_id: int = Path(ge=1),
                usuario=Depends(get_usuario_actual),
                servicio: GastoServicio = Depends(get_gasto_servicio)):
    return servicio.crear(categoria_id, datos, usuario)
