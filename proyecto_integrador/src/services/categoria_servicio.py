"""Reglas de negocio de las categorías."""

from sqlalchemy.orm import Session

from src.core.database import transaccion
from src.core.excepciones import NoEncontrado
from src.repositories.sql import CategoriaRepositorio
from src.schemas.categoria import CategoriaEntrada
from src.services.permisos import es_admin, exigir_dueno_o_admin


class CategoriaServicio:
    def __init__(self, categorias: CategoriaRepositorio, db: Session) -> None:
        self.categorias = categorias
        self.db = db

    def listar(self, usuario):
        return self.categorias.listar(None if es_admin(usuario) else usuario.id)

    def buscar(self, texto: str, usuario):
        return self.categorias.buscar(texto, None if es_admin(usuario) else usuario.id)

    def crear(self, datos: CategoriaEntrada, usuario):
        with transaccion(self.db):
            return self.categorias.crear(datos.nombre, usuario.id)

    def obtener_autorizada(self, categoria_id: int, usuario):
        categoria = self.categorias.obtener(categoria_id)
        if categoria is None:
            raise NoEncontrado(f"La categoría {categoria_id} no existe")
        exigir_dueno_o_admin(usuario, categoria.usuario_id)
        return categoria
