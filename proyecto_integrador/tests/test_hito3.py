"""Doce pruebas del Hito 3 (persistencia y OWASP)."""

from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from src.main import app
from src.models.orm import Categoria, Gasto
from src.repositories.sql import CategoriaRepositorio, GastoRepositorio, UsuarioRepositorio
from src.schemas.gasto import GastoEntrada
from src.services.gasto_servicio import GastoServicio
from tests.conftest import conectar, registrar_y_login, usar_bd

HOY = date.today().isoformat()
ORIGEN_SPA = "https://app.ejemplo.com"
ORIGEN_MALO = "https://atacante.ejemplo.net"


@pytest.fixture
def ana(cliente):
    return registrar_y_login(cliente, "ana")


def crear_categoria(cliente, headers, nombre="Comida"):
    r = cliente.post("/api/categorias", json={"nombre": nombre}, headers=headers)
    assert r.status_code == 201
    return r.json()


def crear_gasto(cliente, headers, categoria_id, monto=100.0, fecha=HOY):
    return cliente.post(f"/api/categorias/{categoria_id}/gastos",
                        json={"monto": monto, "fecha": fecha, "descripcion": "prueba"}, headers=headers)


def contar(bd, modelo) -> int:
    with bd.Sesion() as db:
        return db.scalar(select(func.count()).select_from(modelo))


def test_01_crear_categoria_guarda_fila_en_la_base(cliente, ana, bd):
    cat = crear_categoria(cliente, ana, "Comida")
    with bd.Sesion() as db:
        fila = db.get(Categoria, cat["id"])
        assert fila is not None
        assert (fila.nombre, fila.usuario_id, fila.total) == ("Comida", 1, 0)


def test_02_listar_categorias_desde_la_base(cliente, ana):
    crear_categoria(cliente, ana, "Comida")
    crear_categoria(cliente, ana, "Renta")
    r = cliente.get("/api/categorias", headers=ana)
    assert r.status_code == 200
    assert [c["nombre"] for c in r.json()["categorias"]] == ["Comida", "Renta"]


def test_03_crear_gasto_actualiza_total_en_la_misma_transaccion(cliente, ana, bd):
    cat = crear_categoria(cliente, ana)
    assert crear_gasto(cliente, ana, cat["id"], 120.5).status_code == 201
    assert crear_gasto(cliente, ana, cat["id"], 79.5).status_code == 201
    with bd.Sesion() as db:
        assert db.get(Categoria, cat["id"]).total == 200.0
        assert db.scalar(select(func.count()).select_from(Gasto)) == 2


def test_04_categoria_inexistente_da_404(cliente, ana):
    r = crear_gasto(cliente, ana, 999)
    assert r.status_code == 404
    assert r.json()["error"]["codigo"] == "no_encontrado"


def test_05_gasto_invalido_da_422_y_no_se_guarda(cliente, ana, bd):
    cat = crear_categoria(cliente, ana)
    for monto in (-5, 0, "abc"):
        r = crear_gasto(cliente, ana, cat["id"], monto)
        assert r.status_code == 422
        assert r.json()["error"]["codigo"] == "validacion"
    assert contar(bd, Gasto) == 0


def test_06_eliminar_gasto_borra_fila_y_descuenta_total(cliente, ana, bd):
    cat = crear_categoria(cliente, ana)
    gasto = crear_gasto(cliente, ana, cat["id"], 60).json()
    crear_gasto(cliente, ana, cat["id"], 40)
    assert cliente.delete(f"/api/gastos/{gasto['id']}", headers=ana).status_code == 204
    with bd.Sesion() as db:
        assert db.get(Gasto, gasto["id"]) is None
        assert db.get(Categoria, cat["id"]).total == 40.0


def test_07_consultar_gasto_eliminado_da_404(cliente, ana):
    cat = crear_categoria(cliente, ana)
    gasto = crear_gasto(cliente, ana, cat["id"]).json()
    cliente.delete(f"/api/gastos/{gasto['id']}", headers=ana)
    r = cliente.get(f"/api/gastos/{gasto['id']}", headers=ana)
    assert r.status_code == 404


def test_08_los_datos_persisten_tras_reiniciar(cliente, ana, bd):
    cat = crear_categoria(cliente, ana, "Ahorro")
    crear_gasto(cliente, ana, cat["id"], 500, "2026-10-15")

    # "Reinicio": se descarta el motor y se abre uno nuevo sobre el mismo archivo.
    bd.engine.dispose()
    nueva = conectar(bd.url)
    usar_bd(nueva)
    try:
        with TestClient(app) as reiniciado:
            r = reiniciado.get(f"/api/categorias/{cat['id']}/gastos", params={"mes": "2026-10"}, headers=ana)
            assert r.status_code == 200
            assert r.json()["total"] == 500.0
            assert reiniciado.get("/api/categorias", headers=ana).json()["categorias"][0]["nombre"] == "Ahorro"
    finally:
        nueva.engine.dispose()


def test_09_busqueda_normal(cliente, ana):
    for nombre in ("Comida", "Comidas rápidas", "Renta"):
        crear_categoria(cliente, ana, nombre)
    beto = registrar_y_login(cliente, "beto")
    crear_categoria(cliente, beto, "Comida de beto")

    r = cliente.get("/api/categorias/buscar", params={"texto": "COMI"}, headers=ana)
    assert r.status_code == 200
    assert [c["nombre"] for c in r.json()["categorias"]] == ["Comida", "Comidas rápidas"]


def test_10_payload_de_sql_injection_no_devuelve_la_tabla(cliente, ana, bd):
    crear_categoria(cliente, ana, "Comida")
    crear_categoria(cliente, ana, "Renta")
    for payload in ("' OR '1'='1", "%' OR 1=1 --", "'; DROP TABLE categorias; --", "%", "_"):
        r = cliente.get("/api/categorias/buscar", params={"texto": payload}, headers=ana)
        assert r.status_code == 200, payload
        assert r.json() == {"categorias": []}, payload
    assert contar(bd, Categoria) == 2  # la tabla sigue intacta


def test_11_rollback_de_la_operacion_compuesta(cliente, ana, bd, monkeypatch):
    cat = crear_categoria(cliente, ana)
    assert crear_gasto(cliente, ana, cat["id"], 100).status_code == 201

    def falla(*_args, **_kwargs):
        raise RuntimeError("fallo simulado al actualizar el total")

    monkeypatch.setattr(CategoriaRepositorio, "ajustar_total", falla)

    # 1) A nivel servicio: en la MISMA sesión el gasto insertado (flush) ya no existe.
    with bd.Sesion() as db:
        usuario = UsuarioRepositorio(db).obtener(1)
        servicio = GastoServicio(GastoRepositorio(db), CategoriaRepositorio(db), db)
        with pytest.raises(RuntimeError):
            servicio.crear(cat["id"], GastoEntrada(monto=50, fecha=HOY), usuario)
        assert db.scalar(select(func.count()).select_from(Gasto)) == 1
        assert db.get(Categoria, cat["id"]).total == 100.0

    # 2) Por HTTP: 500 con sobre genérico, sin trazas, y sin cambios parciales.
    with TestClient(app, raise_server_exceptions=False) as c:
        r = crear_gasto(c, ana, cat["id"], 50)
        assert r.status_code == 500
        assert r.json()["error"]["codigo"] == "error_interno"
        assert "Traceback" not in r.text and "RuntimeError" not in r.text
        gasto = c.get(f"/api/categorias/{cat['id']}/gastos", headers=ana).json()["gastos"][0]
        assert c.delete(f"/api/gastos/{gasto['id']}", headers=ana).status_code == 500
    assert contar(bd, Gasto) == 1
    with bd.Sesion() as db:
        assert db.get(Categoria, cat["id"]).total == 100.0


def test_12_cors_solo_autoriza_el_origen_de_la_spa(cliente):
    preflight = {"Access-Control-Request-Method": "GET",
                 "Access-Control-Request-Headers": "Authorization"}

    r = cliente.options("/api/categorias", headers={"Origin": ORIGEN_SPA, **preflight})
    assert r.status_code == 200
    assert r.headers["access-control-allow-origin"] == ORIGEN_SPA

    r = cliente.options("/api/categorias", headers={"Origin": ORIGEN_MALO, **preflight})
    assert r.status_code == 400
    assert "access-control-allow-origin" not in r.headers

    r = cliente.get("/health", headers={"Origin": ORIGEN_MALO})
    assert r.status_code == 200
    assert "access-control-allow-origin" not in r.headers
