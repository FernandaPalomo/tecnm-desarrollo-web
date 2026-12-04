"""Ocho pruebas HTTP del Hito 1 (contrato y mock)."""

from datetime import date, timedelta

HOY = date.today().isoformat()


def crear_categoria(client, nombre="Comida"):
    r = client.post("/api/categorias", json={"nombre": nombre})
    assert r.status_code == 201
    return r.json()


def crear_gasto(client, categoria_id, monto=150.5, fecha=HOY, descripcion="Despensa"):
    return client.post(
        f"/api/categorias/{categoria_id}/gastos",
        json={"monto": monto, "fecha": fecha, "descripcion": descripcion},
    )


def test_01_crear_categoria_valida(client):
    r = client.post("/api/categorias", json={"nombre": "  Transporte  "})
    assert r.status_code == 201
    cuerpo = r.json()
    assert cuerpo["id"] == 1
    assert cuerpo["nombre"] == "Transporte"
    assert cuerpo["usuario_id"] == 1
    assert cuerpo["total"] == 0


def test_02_crear_categoria_invalida_devuelve_422_con_sobre(client):
    r = client.post("/api/categorias", json={})
    assert r.status_code == 422
    error = r.json()["error"]
    assert error["codigo"] == "validacion"
    assert error["detalles"][0]["campo"] == "nombre"

    r = client.post("/api/categorias", json={"nombre": "   "})
    assert r.status_code == 422


def test_03_listar_categorias(client):
    crear_categoria(client, "Comida")
    crear_categoria(client, "Renta")
    r = client.get("/api/categorias")
    assert r.status_code == 200
    nombres = [c["nombre"] for c in r.json()["categorias"]]
    assert nombres == ["Comida", "Renta"]


def test_04_crear_gasto_valido_y_reglas(client):
    cat = crear_categoria(client)
    r = crear_gasto(client, cat["id"], monto=99.999)
    assert r.status_code == 201
    gasto = r.json()
    assert gasto["id"] == 1
    assert gasto["categoria_id"] == cat["id"]
    assert gasto["monto"] == 100.0
    # Reglas del dominio: monto > 0 y fecha no futura
    assert crear_gasto(client, cat["id"], monto=0).status_code == 422
    manana = (date.today() + timedelta(days=1)).isoformat()
    r = crear_gasto(client, cat["id"], fecha=manana)
    assert r.status_code == 422
    assert "futura" in r.json()["error"]["detalles"][0]["mensaje"]


def test_05_crear_gasto_en_categoria_inexistente_da_404(client):
    r = crear_gasto(client, 999)
    assert r.status_code == 404
    assert r.json()["error"]["codigo"] == "no_encontrado"


def test_06_listar_gastos_con_total_y_filtro_por_mes(client):
    cat = crear_categoria(client)
    crear_gasto(client, cat["id"], monto=100, fecha="2026-10-05")
    crear_gasto(client, cat["id"], monto=50.25, fecha="2026-10-20")
    crear_gasto(client, cat["id"], monto=30, fecha="2026-11-01")

    r = client.get(f"/api/categorias/{cat['id']}/gastos")
    assert r.status_code == 200
    assert len(r.json()["gastos"]) == 3
    assert r.json()["total"] == 180.25

    r = client.get(f"/api/categorias/{cat['id']}/gastos", params={"mes": "2026-10"})
    assert r.status_code == 200
    cuerpo = r.json()
    assert cuerpo["mes"] == "2026-10"
    assert [g["monto"] for g in cuerpo["gastos"]] == [100, 50.25]
    assert cuerpo["total"] == 150.25

    assert client.get(f"/api/categorias/{cat['id']}/gastos", params={"mes": "2026-13"}).status_code == 422


def test_07_eliminar_gasto_y_consultarlo(client):
    cat = crear_categoria(client)
    gasto = crear_gasto(client, cat["id"]).json()
    assert client.get(f"/api/gastos/{gasto['id']}").status_code == 200

    r = client.delete(f"/api/gastos/{gasto['id']}")
    assert r.status_code == 204
    assert r.content == b""

    r = client.get(f"/api/gastos/{gasto['id']}")
    assert r.status_code == 404
    assert r.json()["error"]["codigo"] == "no_encontrado"


def test_08_verbo_no_permitido_da_405(client):
    r = client.patch("/api/gastos/1", json={"monto": 1})
    assert r.status_code == 405
    assert r.json()["error"]["codigo"] == "metodo_no_permitido"
