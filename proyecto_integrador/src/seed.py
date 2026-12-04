"""Datos de ejemplo: crea el administrador y un usuario demo con 3 categorías y 5 gastos.

Uso (después de `alembic upgrade head`):
    python -m src.seed

Las contraseñas se leen de ADMIN_USUARIO / ADMIN_PASSWORD / DEMO_PASSWORD (.env); no están en el código.
Es idempotente: si los usuarios ya existen, no duplica nada.
"""

import sys
from datetime import date, timedelta

from src.core.config import settings
from src.core.database import SessionLocal
from src.repositories.sql import CategoriaRepositorio, GastoRepositorio, UsuarioRepositorio
from src.schemas.categoria import CategoriaEntrada
from src.schemas.gasto import GastoEntrada
from src.schemas.usuario import RegistroEntrada
from src.services.auth_servicio import AuthServicio
from src.services.categoria_servicio import CategoriaServicio
from src.services.gasto_servicio import GastoServicio


def _dias_atras(n: int) -> date:
    return date.today() - timedelta(days=n)


GASTOS_DEMO = {
    "Comida": [(450.00, 2, "Despensa semanal"), (120.50, 5, "Comida en la escuela")],
    "Transporte": [(13.00, 1, "Camión"), (250.00, 9, "Gasolina")],
    "Servicios": [(389.00, 12, "Internet del mes")],
}


def main() -> int:
    if not (settings.admin_usuario and settings.admin_password and settings.demo_password):
        print("Define ADMIN_USUARIO, ADMIN_PASSWORD y DEMO_PASSWORD en .env antes de ejecutar el seed.")
        return 1

    db = SessionLocal()
    try:
        usuarios = UsuarioRepositorio(db)
        categorias = CategoriaRepositorio(db)
        auth = AuthServicio(usuarios, db)
        servicio_cat = CategoriaServicio(categorias, db)
        servicio_gastos = GastoServicio(GastoRepositorio(db), categorias, db)

        if usuarios.obtener_por_nombre(settings.admin_usuario) is None:
            auth.registrar(RegistroEntrada(usuario=settings.admin_usuario, password=settings.admin_password),
                           rol="admin")
            print(f"Admin '{settings.admin_usuario}' creado.")

        if usuarios.obtener_por_nombre("demo") is None:
            demo = auth.registrar(RegistroEntrada(usuario="demo", password=settings.demo_password))
            for nombre, gastos in GASTOS_DEMO.items():
                categoria = servicio_cat.crear(CategoriaEntrada(nombre=nombre), demo)
                for monto, dias, descripcion in gastos:
                    datos = GastoEntrada(monto=monto, fecha=_dias_atras(dias), descripcion=descripcion)
                    servicio_gastos.crear(categoria.id, datos, demo)
            print("Usuario 'demo' creado con 3 categorías y 5 gastos.")
        else:
            print("Los datos de ejemplo ya existían; no se duplicó nada.")
        return 0
    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(main())
