"""Modelos ORM (SQLAlchemy 2.x). Deben coincidir con la migración de Alembic."""

from datetime import date

from sqlalchemy import CheckConstraint, Date, ForeignKey, Index, Numeric, String, UniqueConstraint, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.database import Base

DINERO = Numeric(12, 2, asdecimal=False)


class Usuario(Base):
    __tablename__ = "usuarios"
    __table_args__ = (
        UniqueConstraint("usuario", name="uq_usuarios_usuario"),
        CheckConstraint("rol IN ('user', 'admin')", name="ck_usuarios_rol"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario: Mapped[str] = mapped_column(String(30))
    password_hash: Mapped[str] = mapped_column(String(255))
    rol: Mapped[str] = mapped_column(String(10), default="user", server_default="user")


class Categoria(Base):
    __tablename__ = "categorias"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(50))
    total: Mapped[float] = mapped_column(DINERO, default=0, server_default=text("0"))
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id", ondelete="CASCADE"), index=True)

    gastos: Mapped[list["Gasto"]] = relationship(back_populates="categoria", passive_deletes=True)


class Gasto(Base):
    __tablename__ = "gastos"
    __table_args__ = (
        CheckConstraint("monto > 0", name="ck_gastos_monto_positivo"),
        Index("ix_gastos_categoria_fecha", "categoria_id", "fecha"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    categoria_id: Mapped[int] = mapped_column(ForeignKey("categorias.id", ondelete="CASCADE"))
    monto: Mapped[float] = mapped_column(DINERO)
    fecha: Mapped[date] = mapped_column(Date)
    descripcion: Mapped[str] = mapped_column(String(200), default="", server_default="")

    categoria: Mapped[Categoria] = relationship(back_populates="gastos")
