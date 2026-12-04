"""Reglas de negocio de los gastos: pertenencia, total del mes y total acumulado."""

from src.core.excepciones import NoEncontrado
from src.schemas.gasto import GastoEntrada
from src.services.categoria_servicio import CategoriaServicio
from src.services.permisos import exigir_dueno_o_admin


class GastoServicio:
    def __init__(self, gastos, categorias) -> None:
        self.gastos = gastos
        self.categorias = categorias
        self.servicio_categorias = CategoriaServicio(categorias)

    def listar(self, categoria_id: int, mes: str | None, usuario) -> dict:
        self.servicio_categorias.obtener_autorizada(categoria_id, usuario)
        gastos = self.gastos.listar(categoria_id, mes)
        total = round(sum(g.monto for g in gastos), 2)
        return {"gastos": gastos, "mes": mes, "total": total}

    def crear(self, categoria_id: int, datos: GastoEntrada, usuario):
        categoria = self.servicio_categorias.obtener_autorizada(categoria_id, usuario)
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
        self.gastos.eliminar(gasto)
        self.categorias.ajustar_total(categoria, -gasto.monto)
