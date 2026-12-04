"""Diez pruebas del Hito 2 (capas y seguridad)."""

from datetime import date

import jwt

from src.core.config import settings
from tests.conftest import PASSWORD, registrar_y_login

HOY = date.today().isoformat()


def crear_categoria_con_gasto(cliente, headers, nombre="Comida", monto=120.0):
    cat = cliente.post("/api/categorias", json={"nombre": nombre}, headers=headers).json()
    gasto = cliente.post(f"/api/categorias/{cat['id']}/gastos",
                         json={"monto": monto, "fecha": HOY}, headers=headers).json()
    return cat, gasto


def test_01_registro_valido_no_devuelve_password(cliente):
    r = cliente.post("/api/registro", json={"usuario": "ana", "password": PASSWORD})
    assert r.status_code == 201
    cuerpo = r.json()
    assert cuerpo == {"id": 1, "usuario": "ana", "rol": "user"}
    assert "password" not in r.text and "hash" not in r.text


def test_02_registro_duplicado_da_409(cliente):
    datos = {"usuario": "ana", "password": PASSWORD}
    assert cliente.post("/api/registro", json=datos).status_code == 201
    r = cliente.post("/api/registro", json=datos)
    assert r.status_code == 409
    assert r.json()["error"]["codigo"] == "conflicto"


def test_03_login_correcto_devuelve_jwt_con_rol_y_expiracion(cliente):
    cliente.post("/api/registro", json={"usuario": "ana", "password": PASSWORD})
    r = cliente.post("/api/token", json={"usuario": "ana", "password": PASSWORD})
    assert r.status_code == 200
    cuerpo = r.json()
    assert cuerpo["token_type"] == "bearer"
    payload = jwt.decode(cuerpo["access_token"], settings.secret_key, algorithms=[settings.jwt_algoritmo])
    assert payload["sub"] == "1"
    assert payload["rol"] == "user"
    assert payload["exp"] > payload["iat"]


def test_04_login_incorrecto_da_401(cliente):
    cliente.post("/api/registro", json={"usuario": "ana", "password": PASSWORD})
    r = cliente.post("/api/token", json={"usuario": "ana", "password": "otra-clave"})
    assert r.status_code == 401
    assert r.json()["error"]["codigo"] == "no_autenticado"
    r = cliente.post("/api/token", json={"usuario": "nadie", "password": PASSWORD})
    assert r.status_code == 401


def test_05_ruta_protegida_con_token_da_200(cliente):
    headers = registrar_y_login(cliente, "ana")
    cliente.post("/api/categorias", json={"nombre": "Comida"}, headers=headers)
    r = cliente.get("/api/categorias", headers=headers)
    assert r.status_code == 200
    assert [c["nombre"] for c in r.json()["categorias"]] == ["Comida"]


def test_06_ruta_protegida_sin_token_da_401(cliente):
    r = cliente.get("/api/categorias")
    assert r.status_code == 401
    assert r.headers["www-authenticate"] == "Bearer"
    assert r.json()["error"]["codigo"] == "no_autenticado"


def test_07_token_alterado_da_401(cliente):
    headers = registrar_y_login(cliente, "ana")
    token = headers["Authorization"].removeprefix("Bearer ")
    # Firma alterada y token firmado con otra clave: ambos deben dar 401, nunca 500.
    alterado = token[:-4] + ("AAAA" if not token.endswith("AAAA") else "BBBB")
    falso = jwt.encode({"sub": "1", "rol": "admin", "exp": 9999999999}, "otra-clave", algorithm="HS256")
    for t in (alterado, falso, "no-es-un-jwt"):
        r = cliente.get("/api/categorias", headers={"Authorization": f"Bearer {t}"})
        assert r.status_code == 401, t


def test_08_dueno_elimina_su_gasto(cliente):
    ana = registrar_y_login(cliente, "ana")
    cat, gasto = crear_categoria_con_gasto(cliente, ana, monto=80)
    r = cliente.delete(f"/api/gastos/{gasto['id']}", headers=ana)
    assert r.status_code == 204
    r = cliente.get(f"/api/categorias/{cat['id']}/gastos", headers=ana)
    assert r.json()["gastos"] == []
    assert cliente.get("/api/categorias", headers=ana).json()["categorias"][0]["total"] == 0


def test_09_otro_usuario_no_puede_eliminar_ni_ver(cliente):
    ana = registrar_y_login(cliente, "ana")
    beto = registrar_y_login(cliente, "beto")
    cat, gasto = crear_categoria_con_gasto(cliente, ana)

    r = cliente.delete(f"/api/gastos/{gasto['id']}", headers=beto)
    assert r.status_code == 403
    assert r.json()["error"]["codigo"] == "prohibido"
    assert cliente.get(f"/api/categorias/{cat['id']}/gastos", headers=beto).status_code == 403
    assert cliente.get("/api/categorias", headers=beto).json()["categorias"] == []
    # El gasto sigue existiendo para su dueña
    assert cliente.get(f"/api/gastos/{gasto['id']}", headers=ana).status_code == 200


def test_10_admin_lista_todas_y_puede_eliminar(cliente, admin_headers):
    ana = registrar_y_login(cliente, "ana")
    beto = registrar_y_login(cliente, "beto")
    crear_categoria_con_gasto(cliente, ana, "Comida")
    _, gasto_beto = crear_categoria_con_gasto(cliente, beto, "Renta")

    r = cliente.get("/api/categorias", headers=admin_headers)
    assert r.status_code == 200
    assert sorted(c["nombre"] for c in r.json()["categorias"]) == ["Comida", "Renta"]
    assert len(cliente.get("/api/categorias", headers=ana).json()["categorias"]) == 1

    assert cliente.delete(f"/api/gastos/{gasto_beto['id']}", headers=admin_headers).status_code == 204
