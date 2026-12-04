# Checkpoint 01 · Proyecto Integrador

**Equipo:** Fernanda de Jesus Pat Palomo (23531112) · individual  
**Dominio:** Categoría → Gasto (MisFinanzas)  
**Checkpoint:** 01  
**Hito en curso:** 2  
**Fecha:** 04/12/2026  
**Repositorio:** https://github.com/FernandaPalomo/tecnm-desarrollo-web/tree/main/proyecto_integrador

---

## 1. Hecho (con evidencia)

- [x] API en memoria con `Categoria` 1:N `Gasto` y usuario fijo — evidencia: tag `v0.1-hito1`
- [x] Validación de monto (> 0), fecha no futura y nombre (1–50) con sobre de error uniforme — evidencia: `tests/test_hito1.py` (pruebas 2 y 4)
- [x] Total por mes con `?mes=AAAA-MM` — evidencia: prueba 6
- [x] 404 para recursos inexistentes y 405 para verbos no permitidos — evidencia: pruebas 5, 7 y 8

**Tag o commit actual:** `v0.1-hito1`  
**Pruebas en verde:** `8/8`  
**OpenAPI:** http://127.0.0.1:8000/docs

## 2. Siguiente

1. [ ] Separar `routers/`, `services/`, `repositories/`, `schemas/`, `core/`.
2. [ ] Registro con bcrypt y login con JWT (`sub`, `rol`, `exp`).
3. [ ] Roles `user`/`admin`, 401 vs 403 y 10 pruebas.

**Fecha estimada de cierre:** sesión 20.

## 3. Bloqueo

Sin bloqueos por ahora.

## 4. Demo de 3 minutos

1. Abrir Swagger en `/docs`.
2. Crear la categoría “Comida”.
3. Registrar dos gastos.
4. Listar con `?mes=` y mostrar el total.
5. Eliminar un gasto y consultarlo (404).
6. Enviar `{}` y mostrar el 422 con el sobre de error.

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

- ¿Es suficiente un `float` redondeado a 2 decimales para el monto o se prefiere `Decimal`?

## 7. Compromiso

- [x] Revisé este checkpoint.
- [x] El siguiente paso tiene responsable (Fernanda Pat) y fecha.
- [x] El repositorio está actualizado y el tag es accesible.

**Firma:** Fernanda de Jesus Pat Palomo
