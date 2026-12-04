"""Rutas sobre un gasto individual."""

from fastapi import APIRouter, Depends, Path, Response, status

from src.core.dependencias import get_gasto_servicio, get_usuario_actual
from src.routers.respuestas import ERR_401, ERR_403, ERR_404
from src.schemas.gasto import GastoSalida
from src.services.gasto_servicio import GastoServicio

router = APIRouter(prefix="/api/gastos", tags=["gastos"], responses={**ERR_401, **ERR_403, **ERR_404})


@router.get("/{gasto_id}", response_model=GastoSalida, summary="Consulta un gasto")
def obtener_gasto(gasto_id: int = Path(ge=1), usuario=Depends(get_usuario_actual),
                  servicio: GastoServicio = Depends(get_gasto_servicio)):
    return servicio.obtener(gasto_id, usuario)


@router.delete("/{gasto_id}", status_code=status.HTTP_204_NO_CONTENT,
               summary="Elimina un gasto (dueño o admin)")
def eliminar_gasto(gasto_id: int = Path(ge=1), usuario=Depends(get_usuario_actual),
                   servicio: GastoServicio = Depends(get_gasto_servicio)):
    servicio.eliminar(gasto_id, usuario)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
