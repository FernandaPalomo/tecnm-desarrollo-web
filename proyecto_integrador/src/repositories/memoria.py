"""Repositorios en memoria. No importan FastAPI: solo guardan y recuperan entidades."""

from datetime import date

from src.models.entidades import Categoria, Gasto, Usuario


class UsuarioRepositorio:
    def __init__(self) -> None:
        self._datos: dict[int, Usuario] = {}
        self._sig = 1

    def crear(self, usuario: str, password_hash: str, rol: str = "user") -> Usuario:
        nuevo = Usuario(id=self._sig, usuario=usuario, password_hash=password_hash, rol=rol)
        self._datos[nuevo.id] = nuevo
        self._sig += 1
        return nuevo

    def obtener(self, usuario_id: int) -> Usuario | None:
        return self._datos.get(usuario_id)

    def obtener_por_nombre(self, usuario: str) -> Usuario | None:
        return next((u for u in self._datos.values() if u.usuario == usuario), None)


class CategoriaRepositorio:
    def __init__(self) -> None:
        self._datos: dict[int, Categoria] = {}
        self._sig = 1

    def crear(self, nombre: str, usuario_id: int) -> Categoria:
        nueva = Categoria(id=self._sig, nombre=nombre, usuario_id=usuario_id)
        self._datos[nueva.id] = nueva
        self._sig += 1
        return nueva

    def listar(self, usuario_id: int | None = None) -> list[Categoria]:
        """Con usuario_id devuelve solo las suyas; con None devuelve todas (admin)."""
        return [c for c in self._datos.values() if usuario_id is None or c.usuario_id == usuario_id]

    def obtener(self, categoria_id: int) -> Categoria | None:
        return self._datos.get(categoria_id)

    def ajustar_total(self, categoria: Categoria, delta: float) -> None:
        categoria.total = round(categoria.total + delta, 2)


class GastoRepositorio:
    def __init__(self) -> None:
        self._datos: dict[int, Gasto] = {}
        self._sig = 1

    def crear(self, categoria_id: int, monto: float, fecha: date, descripcion: str) -> Gasto:
        nuevo = Gasto(id=self._sig, categoria_id=categoria_id, monto=monto, fecha=fecha,
                      descripcion=descripcion)
        self._datos[nuevo.id] = nuevo
        self._sig += 1
        return nuevo

    def listar(self, categoria_id: int, mes: str | None = None) -> list[Gasto]:
        gastos = [g for g in self._datos.values() if g.categoria_id == categoria_id]
        if mes:
            gastos = [g for g in gastos if g.fecha.strftime("%Y-%m") == mes]
        return sorted(gastos, key=lambda g: (g.fecha, g.id))

    def obtener(self, gasto_id: int) -> Gasto | None:
        return self._datos.get(gasto_id)

    def eliminar(self, gasto: Gasto) -> None:
        self._datos.pop(gasto.id, None)
