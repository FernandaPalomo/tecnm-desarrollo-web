# Checkpoint 02 · Proyecto Integrador

**Equipo:** Fernanda de Jesus Pat Palomo (23531112) · individual  
**Dominio:** Categoría → Gasto (MisFinanzas)  
**Checkpoint:** 02  
**Hito en curso:** 3  
**Fecha:** 04/12/2026  
**Repositorio:** https://github.com/FernandaPalomo/tecnm-desarrollo-web/tree/main/proyecto_integrador

---

## 1. Hecho (con evidencia)

- [x] Capas separadas `routers/ services/ repositories/ schemas/ models/ core/` — evidencia: tag `v0.2-hito2`
- [x] Registro con bcrypt (201, 409 si se repite) y login con JWT (`sub`, `rol`, `exp`) — evidencia: `tests/test_hito2.py` pruebas 1–4
- [x] 401 sin token / token alterado y 403 para recursos ajenos — evidencia: pruebas 6, 7 y 9
- [x] Admin ve todas las categorías y puede eliminar cualquier gasto — evidencia: prueba 10
- [x] Repositorios inyectados con `Depends` y sustituidos en pruebas con `dependency_overrides`

**Tag o commit actual:** `v0.2-hito2`  
**Pruebas en verde:** `18/18` (8 del Hito 1 + 10 del Hito 2)  
**OpenAPI:** http://127.0.0.1:8000/docs

## 2. Siguiente

1. [ ] Modelos SQLAlchemy y migración Alembic (`upgrade`/`downgrade`).
2. [ ] Transacción: crear/eliminar gasto y actualizar el total de la categoría (todo o nada).
3. [ ] Búsqueda parametrizada, CORS con lista blanca, seed y 12 pruebas.

**Fecha estimada de cierre:** sesión 30.

## 3. Bloqueo

Sin bloqueos por ahora.

## 4. Demo de 3 minutos

1. Registrar a “ana” y a “beto”.
2. Login de ana y mostrar el token (decodificado: `sub`, `rol`, `exp`).
3. Crear categoría y gasto con el token.
4. Quitar el token → 401.
5. Beto intenta eliminar el gasto de ana → 403.
6. Login como admin y listar todas las categorías.
7. `pytest -q`.

## 5. Evidencia de pruebas

```text
$ pytest -q
...............................                                    [100%]
=========================== warnings summary ===========================
(3 advertencias de librerías: opentelemetry, starlette.testclient y la clave
corta usada a propósito en test_hito2.py::test_07_token_alterado_da_401)
```

Suite completa (Hito 1 + Hito 2 + Hito 3 + migración) ejecutada el 04/12/2026 en GitHub
Codespaces con Python 3.14.2: todas las pruebas en verde, sin fallos ni errores.
Captura: [evidencias/pytest-2026-12-04.png](evidencias/pytest-2026-12-04.png)

## 6. Preguntas para el docente

- ¿Se acepta crear el admin inicial con variables de entorno (`ADMIN_USUARIO`, `ADMIN_PASSWORD`) en lugar de un endpoint?

## 7. Compromiso

- [x] Revisé este checkpoint.
- [x] El siguiente paso tiene responsable (Fernanda Pat) y fecha.
- [x] El repositorio está actualizado y el tag es accesible.

**Firma:** Fernanda de Jesus Pat Palomo
