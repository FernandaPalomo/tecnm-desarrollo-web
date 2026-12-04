"""Esquema inicial: usuarios, categorias y gastos (1:N).

Revision ID: 0001
Revises:
Create Date: 2026-12-04
"""
from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "usuarios",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("usuario", sa.String(30), nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("rol", sa.String(10), nullable=False, server_default="user"),
        sa.UniqueConstraint("usuario", name="uq_usuarios_usuario"),
        sa.CheckConstraint("rol IN ('user', 'admin')", name="ck_usuarios_rol"),
    )
    op.create_table(
        "categorias",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("nombre", sa.String(50), nullable=False),
        sa.Column("total", sa.Numeric(12, 2), nullable=False, server_default=sa.text("0")),
        sa.Column("usuario_id", sa.Integer(),
                  sa.ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False),
    )
    op.create_index("ix_categorias_usuario_id", "categorias", ["usuario_id"])
    op.create_table(
        "gastos",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("categoria_id", sa.Integer(),
                  sa.ForeignKey("categorias.id", ondelete="CASCADE"), nullable=False),
        sa.Column("monto", sa.Numeric(12, 2), nullable=False),
        sa.Column("fecha", sa.Date(), nullable=False),
        sa.Column("descripcion", sa.String(200), nullable=False, server_default=""),
        sa.CheckConstraint("monto > 0", name="ck_gastos_monto_positivo"),
    )
    op.create_index("ix_gastos_categoria_fecha", "gastos", ["categoria_id", "fecha"])


def downgrade() -> None:
    op.drop_index("ix_gastos_categoria_fecha", table_name="gastos")
    op.drop_table("gastos")
    op.drop_index("ix_categorias_usuario_id", table_name="categorias")
    op.drop_table("categorias")
    op.drop_table("usuarios")
