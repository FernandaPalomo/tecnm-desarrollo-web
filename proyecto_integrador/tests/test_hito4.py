"""Flujo E2E mínimo del Hito 4.
Ejecutar:  pytest -v tests/test_e2e.py
Con la API ya corriendo:  BASE_URL=http://localhost:8000 pytest -v
Sin BASE_URL se usa TestClient de FastAPI (src.main:app).
Ajusta las rutas/campos a tu API.
"""
import os
import uuid
import pytest

R_REGISTRO = "/auth/registro"
R_LOGIN = "/auth/login"
R_PRINCIPAL = "/libros"
R_HIJOS = "/libros/{pid}/resenas"
R_HIJO = "/libros/{pid}/resenas/{hid}"
CAMPO_P = "titulo"
CAMPO_H = "texto"


@pytest.fixture(scope="module")
def client():
    base = os.getenv("BASE_URL")
    if base:
        import httpx
        with httpx.Client(base_url=base, timeout=10) as c:
            yield c
    else:
        from fastapi.testclient import TestClient
        from src.main import app
        with TestClient(app) as c:
            yield c


def _usuario():
    return f"user_{uuid.uuid4().hex[:8]}", "Clave-Segura-123"


def _registrar_y_loguear(client):
    u, p = _usuario()
    r = client.post(R_REGISTRO, json={"username": u, "password": p})
    assert r.status_code == 201, r.text
    r = client.post(R_LOGIN, data={"username": u, "password": p})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200 and r.json() == {"status": "ok"}


def test_flujo_completo(client):
    h = _registrar_y_loguear(client)                                   # 1-2

    r = client.post(R_PRINCIPAL, json={CAMPO_P: "Principal E2E"}, headers=h)   # 3
    assert r.status_code == 201, r.text
    pid = r.json()["id"]

    r = client.post(R_HIJOS.format(pid=pid), json={CAMPO_H: "Hijo E2E"}, headers=h)  # 4
    assert r.status_code == 201, r.text
    hid = r.json()["id"]

    r = client.get(R_HIJOS.format(pid=pid), headers=h)
    assert r.status_code == 200
    assert any(x["id"] == hid for x in r.json())

    r = client.delete(R_HIJO.format(pid=pid, hid=hid), headers=h)      # 5
    assert r.status_code == 204
    r = client.get(R_HIJOS.format(pid=pid), headers=h)
    assert all(x["id"] != hid for x in r.json())


def test_sin_token_401(client):                                         # 6
    assert client.get(R_PRINCIPAL).status_code == 401


def test_recurso_ajeno_403(client):                                     # 7
    dueno = _registrar_y_loguear(client)
    intruso = _registrar_y_loguear(client)
    r = client.post(R_PRINCIPAL, json={CAMPO_P: "Del dueño"}, headers=dueno)
    pid = r.json()["id"]
    r = client.post(R_HIJOS.format(pid=pid), json={CAMPO_H: "Privado"}, headers=dueno)
    hid = r.json()["id"]
    r = client.delete(R_HIJO.format(pid=pid, hid=hid), headers=intruso)
    assert r.status_code == 403


def test_422_datos_invalidos(client):
    h = _registrar_y_loguear(client)
    r = client.post(R_PRINCIPAL, json={}, headers=h)
    assert r.status_code == 422
