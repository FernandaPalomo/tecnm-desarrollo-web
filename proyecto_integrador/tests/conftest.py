"""Fixtures compartidas.

Cada prueba recibe repositorios nuevos inyectados con app.dependency_overrides,
así ninguna prueba depende del estado de otra.
"""

import pytest
from fastapi.testclient import TestClient

from src.core import dependencias as deps
from src.core.seguridad import hash_password
from src.main import app
from src.repositories.memoria import CategoriaRepositorio, GastoRepositorio, UsuarioRepositorio

PASSWORD = "secreta123"


@pytest.fixture
def repos():
    return {
        "usuarios": UsuarioRepositorio(),
        "categorias": CategoriaRepositorio(),
        "gastos": GastoRepositorio(),
    }


@pytest.fixture
def cliente(repos):
    """Cliente sin autenticar."""
    app.dependency_overrides[deps.get_repo_usuarios] = lambda: repos["usuarios"]
    app.dependency_overrides[deps.get_repo_categorias] = lambda: repos["categorias"]
    app.dependency_overrides[deps.get_repo_gastos] = lambda: repos["gastos"]
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def registrar_y_login(cliente, usuario: str, password: str = PASSWORD) -> dict:
    r = cliente.post("/api/registro", json={"usuario": usuario, "password": password})
    assert r.status_code == 201, r.text
    r = cliente.post("/api/token", json={"usuario": usuario, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture
def client(cliente):
    """Cliente autenticado como 'ana' (primer usuario, id = 1). Lo usan las pruebas del Hito 1."""
    cliente.headers.update(registrar_y_login(cliente, "ana"))
    return cliente


@pytest.fixture
def admin_headers(cliente, repos):
    repos["usuarios"].crear("admin", hash_password("admin12345"), "admin")
    r = cliente.post("/api/token", json={"usuario": "admin", "password": "admin12345"})
    assert r.status_code == 200
    assert r.json()["rol"] == "admin"
    return {"Authorization": f"Bearer {r.json()['access_token']}"}
