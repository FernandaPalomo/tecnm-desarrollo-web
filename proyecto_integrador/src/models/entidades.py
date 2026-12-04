"""Entidades internas del dominio (Hito 2: objetos en memoria)."""

from dataclasses import dataclass
from datetime import date


@dataclass
class Usuario:
    id: int
    usuario: str
    password_hash: str
    rol: str = "user"


@dataclass
class Categoria:
    id: int
    nombre: str
    usuario_id: int
    total: float = 0.0


@dataclass
class Gasto:
    id: int
    categoria_id: int
    monto: float
    fecha: date
    descripcion: str = ""
