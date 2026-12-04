"""Repositorios con SQLAlchemy. No importan FastAPI ni hacen commit: la transacción
la decide el servicio. Todas las consultas usan parámetros enlazados (bind params);
nunca se concatena texto del usuario en SQL.
"""

from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from src.models.orm import Categoria, Gasto, Usuario


def rango_del_mes(mes: str) -> tuple[date, date]:
    """'2026-10' → (2026-10-01, 2026-11-01). Funciona igual en SQLite y PostgreSQL."""
    anio, numero = (int(p) for p in mes.split("-"))
    inicio = date(anio, numero, 1)
    fin = date(anio + 1, 1, 1) if numero == 12 else date(anio, numero + 1, 1)
    return inicio, fin


class UsuarioRepositorio:
    def __init__(self, db: Session) -> None:
        self.db = db

    def crear(self, usuario: str, password_hash: str, rol: str = "user") -> Usuario:
        nuevo = Usuario(usuario=usuario, password_hash=password_hash, rol=rol)
        self.db.add(nuevo)
        self.db.flush()
        return nuevo

    def obtener(self, usuario_id: int) -> Usuario | None:
        return self.db.get(Usuario, usuario_id)

    def obtener_por_nombre(self, usuario: str) -> Usuario | None:
        return self.db.scalars(select(Usuario).where(Usuario.usuario == usuario)).first()


class CategoriaRepositorio:
    def __init__(self, db: Session) -> None:
        self.db = db

    def crear(self, nombre: str, usuario_id: int) -> Categoria:
        nueva = Categoria(nombre=nombre, usuario_id=usuario_id, total=0)
        self.db.add(nueva)
        self.db.flush()
        return nueva

    def listar(self, usuario_id: int | None = None) -> list[Categoria]:
        """Con usuario_id devuelve solo las suyas; con None devuelve todas (admin)."""
        consulta = select(Categoria).order_by(Categoria.id)
        if usuario_id is not None:
            consulta = consulta.where(Categoria.usuario_id == usuario_id)
        return list(self.db.scalars(consulta))

    def buscar(self, texto: str, usuario_id: int | None = None) -> list[Categoria]:
        """Búsqueda por nombre. `texto` viaja como parámetro (… LIKE ?), no como SQL."""
        # También se escapan los comodines de LIKE para que "%" o "_" se busquen literalmente.
        literal = texto.lower().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        patron = f"%{literal}%"
        consulta = (
            select(Categoria)
            .where(func.lower(Categoria.nombre).like(patron, escape="\\"))
            .order_by(Categoria.id)
        )
        if usuario_id is not None:
            consulta = consulta.where(Categoria.usuario_id == usuario_id)
        return list(self.db.scalars(consulta))

    def obtener(self, categoria_id: int) -> Categoria | None:
        return self.db.get(Categoria, categoria_id)

    def ajustar_total(self, categoria: Categoria, delta: float) -> None:
        categoria.total = round((categoria.total or 0) + delta, 2)
        self.db.flush()


class GastoRepositorio:
    def __init__(self, db: Session) -> None:
        self.db = db

    def crear(self, categoria_id: int, monto: float, fecha: date, descripcion: str) -> Gasto:
        nuevo = Gasto(categoria_id=categoria_id, monto=monto, fecha=fecha, descripcion=descripcion)
        self.db.add(nuevo)
        self.db.flush()
        return nuevo

    def _filtros(self, categoria_id: int, mes: str | None) -> list:
        filtros = [Gasto.categoria_id == categoria_id]
        if mes:
            inicio, fin = rango_del_mes(mes)
            filtros += [Gasto.fecha >= inicio, Gasto.fecha < fin]
        return filtros

    def listar(self, categoria_id: int, mes: str | None = None) -> list[Gasto]:
        consulta = select(Gasto).where(*self._filtros(categoria_id, mes)).order_by(Gasto.fecha, Gasto.id)
        return list(self.db.scalars(consulta))

    def total(self, categoria_id: int, mes: str | None = None) -> float:
        """El total del mes se calcula en la consulta (SUM), no en Python."""
        consulta = select(func.coalesce(func.sum(Gasto.monto), 0)).where(*self._filtros(categoria_id, mes))
        return round(float(self.db.scalar(consulta) or 0), 2)

    def obtener(self, gasto_id: int) -> Gasto | None:
        return self.db.get(Gasto, gasto_id)

    def eliminar(self, gasto: Gasto) -> None:
        self.db.delete(gasto)
        self.db.flush()
