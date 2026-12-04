"""MisFinanzas · API del Proyecto Integrador (Hito 3: persistencia y OWASP)."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.core.config import settings
from src.core.manejadores import registrar_manejadores
from src.routers import auth, categorias, gastos, sistema

app = FastAPI(
    title="MisFinanzas API",
    version="0.3.0",
    description=(
        "Gestor de finanzas personales: cada persona organiza sus **gastos** dentro de "
        "**categorías** y consulta el total por mes.\n\n"
        "1. Crea una cuenta en `POST /api/registro`.\n"
        "2. Obtén el token en `POST /api/token`.\n"
        "3. Pulsa **Authorize** y pega el `access_token`.\n\n"
        "Proyecto Integrador · Desarrollo de Aplicaciones Web (DAB-2201) · "
        "Fernanda de Jesus Pat Palomo (23531112)."
    ),
)

# CORS con lista blanca (CORS_ORIGENES); nunca "*".
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.lista_cors,
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

registrar_manejadores(app)

app.include_router(sistema.router)
app.include_router(auth.router)
app.include_router(categorias.router)
app.include_router(gastos.router)
