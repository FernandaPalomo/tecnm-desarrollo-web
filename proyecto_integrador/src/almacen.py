"""Almacenamiento en memoria del Hito 1 (sin base de datos todavía)."""

from datetime import date


class Almacen:
    def __init__(self) -> None:
        self.reiniciar()

    def reiniciar(self) -> None:
        self.categorias: dict[int, dict] = {}
        self.gastos: dict[int, dict] = {}
        self._sig_categoria = 1
        self._sig_gasto = 1

    # --- categorías ---
    def crear_categoria(self, nombre: str, usuario_id: int) -> dict:
        categoria = {"id": self._sig_categoria, "nombre": nombre, "usuario_id": usuario_id}
        self.categorias[categoria["id"]] = categoria
        self._sig_categoria += 1
        return categoria

    def listar_categorias(self, usuario_id: int) -> list[dict]:
        return [c for c in self.categorias.values() if c["usuario_id"] == usuario_id]

    def obtener_categoria(self, categoria_id: int) -> dict | None:
        return self.categorias.get(categoria_id)

    def total_categoria(self, categoria_id: int) -> float:
        return round(sum(g["monto"] for g in self.gastos.values() if g["categoria_id"] == categoria_id), 2)

    # --- gastos ---
    def crear_gasto(self, categoria_id: int, monto: float, fecha: date, descripcion: str) -> dict:
        gasto = {
            "id": self._sig_gasto,
            "categoria_id": categoria_id,
            "monto": monto,
            "fecha": fecha,
            "descripcion": descripcion,
        }
        self.gastos[gasto["id"]] = gasto
        self._sig_gasto += 1
        return gasto

    def listar_gastos(self, categoria_id: int, mes: str | None = None) -> list[dict]:
        gastos = [g for g in self.gastos.values() if g["categoria_id"] == categoria_id]
        if mes:
            gastos = [g for g in gastos if g["fecha"].strftime("%Y-%m") == mes]
        return sorted(gastos, key=lambda g: (g["fecha"], g["id"]))

    def obtener_gasto(self, gasto_id: int) -> dict | None:
        return self.gastos.get(gasto_id)

    def eliminar_gasto(self, gasto_id: int) -> bool:
        return self.gastos.pop(gasto_id, None) is not None


almacen = Almacen()
