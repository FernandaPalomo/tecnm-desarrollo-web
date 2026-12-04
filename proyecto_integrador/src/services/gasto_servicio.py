"""Reglas de negocio de los gastos.

Operación compuesta y transaccional: registrar (o eliminar) un gasto y actualizar el
total acumulado de su categoría. Si la segunda parte falla, la primera se revierte.
"""

from sqlalchemy.orm import Session

from src.core.database import transaccion
from src.core.excepciones import NoEncontrado
from src.repositories.sql import CategoriaRepositorio, GastoRepositorio
from src.schemas.gasto import GastoEntrada
from src.services.categoria_servicio import CategoriaServicio
from src.services.permisos import exigir_dueno_o_admin


class GastoServicio:
    def __init__(self, gastos: GastoRepositorio, categorias: CategoriaRepositorio, db: Session) -> None:
        self.gastos = gastos
        self.categorias = categorias
        self.db = db
        self.servicio_categorias = CategoriaServicio(categorias, db)

    def listar(self, categoria_id: int, mes: str | None, usuario) -> dict:
        self.servicio_categorias.obtener_autorizada(categoria_id, usuario)
        return {
            "gastos": self.gastos.listar(categoria_id, mes),
            "mes": mes,
            "total": self.gastos.total(categoria_id, mes),
        }

    def crear(self, categoria_id: int, datos: GastoEntrada, usuario):
        categoria = self.servicio_categorias.obtener_autorizada(categoria_id, usuario)
        with transaccion(self.db):
            gasto = self.gastos.crear(categoria.id, datos.monto, datos.fecha, datos.descripcion)
            self.categorias.ajustar_total(categoria, datos.monto)
        return gasto

    def _gasto_autorizado(self, gasto_id: int, usuario):
        gasto = self.gastos.obtener(gasto_id)
        if gasto is None:
            raise NoEncontrado(f"El gasto {gasto_id} no existe")
        categoria = self.categorias.obtener(gasto.categoria_id)
        exigir_dueno_o_admin(usuario, categoria.usuario_id)
        return gasto, categoria

    def obtener(self, gasto_id: int, usuario):
        gasto, _ = self._gasto_autorizado(gasto_id, usuario)
        return gasto

    def eliminar(self, gasto_id: int, usuario) -> None:
        gasto, categoria = self._gasto_autorizado(gasto_id, usuario)
        with transaccion(self.db):
            monto = gasto.monto
            self.gastos.eliminar(gasto)
            self.categorias.ajustar_total(categoria, -monto)
