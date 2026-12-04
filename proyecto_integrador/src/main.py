"""MisFinanzas · API del Proyecto Integrador (Hito 2: capas y seguridad)."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.core.config import settings
from src.core.dependencias import get_repo_usuarios
from src.core.manejadores import registrar_manejadores
from src.routers import auth, categorias, gastos, sistema
from src.services.auth_servicio import AuthServicio
from src.schemas.usuario import RegistroEntrada


@asynccontextmanager
async def ciclo_de_vida(_: FastAPI):
    # Admin inicial opcional, definido por variables de entorno (nunca en el código).
    if settings.admin_usuario and settings.admin_password:
        servicio = AuthServicio(get_repo_usuarios())
        if servicio.usuarios.obtener_por_nombre(settings.admin_usuario) is None:
            datos = RegistroEntrada(usuario=settings.admin_usuario, password=settings.admin_password)
            servicio.registrar(datos, rol="admin")
    yield


app = FastAPI(
    title="MisFinanzas API",
    version="0.2.0",
    description=(
        "Gestor de finanzas personales: cada persona organiza sus **gastos** dentro de "
        "**categorías** y consulta el total por mes.\n\n"
        "1. Crea una cuenta en `POST /api/registro`.\n"
        "2. Obtén el token en `POST /api/token`.\n"
        "3. Pulsa **Authorize** y pega el `access_token`.\n\n"
        "Proyecto Integrador · Desarrollo de Aplicaciones Web (DAB-2201) · "
        "Fernanda de Jesus Pat Palomo (23531112)."
    ),
    lifespan=ciclo_de_vida,
)
registrar_manejadores(app)

app.include_router(sistema.router)
app.include_router(auth.router)
app.include_router(categorias.router)
app.include_router(gastos.router)
