# Decisiones del proyecto

**Equipo:** Fernanda de Jesus Pat Palomo (23531112) · proyecto individual  
**Dominio:** Categoría → Gasto (MisFinanzas)

> Una página por hito. No es un diario: es el registro de las decisiones que explican **por qué** el proyecto es como es.

---

## Hito 1 · Contrato y mock

**Fecha:** 04/12/2026  
**Tag:** `v0.1-hito1`

- **Qué construí:** una API FastAPI en memoria con `Categoria` 1:N `Gasto`, siete rutas (health, listar/crear categorías, listar/crear gastos, consultar/eliminar gasto), OpenAPI en `/docs` y ocho pruebas `pytest` + `TestClient`.
- **Decisión de diseño:** separar los DTOs de entrada (`CategoriaEntrada`, `GastoEntrada`) de los de salida. Las entradas usan `extra="forbid"`, así el cliente no puede mandar `id`, `usuario_id` ni `total` (evita asignación masiva). Las reglas del dominio (monto > 0, fecha no futura) viven en el DTO para que también aparezcan en OpenAPI.
- **Sobre de error uniforme:** tres manejadores (`ErrorAPI`, `RequestValidationError`, `HTTPException` de Starlette) devuelven siempre `{"error":{"codigo","mensaje","detalles?"}}`, incluido el 405 y el 404 de rutas inexistentes.
- **Alternativa descartada:** devolver el formato de error por defecto de FastAPI (`{"detail": ...}`); es distinto para 422 y para 404, y el cliente tendría que manejar dos formas.
- **Trade-off aceptado:** el monto se maneja como `float` redondeado a 2 decimales en lugar de `Decimal`; es más simple de serializar a JSON y suficiente para montos personales, a cambio de posibles errores de redondeo en sumas muy grandes.
- **Qué falta para el Hito 2:** separar router/servicio/repositorio, registro con hash, login con JWT, roles `user`/`admin` y quitar el usuario fijo.

---

## Hito 2 · Capas y seguridad

**Fecha:** [DD/MM/AAAA]  
**Tag:** `v0.2-hito2`

- **Qué construí:** [resumen]
- **Decisión de diseño:** [ ]
- **Alternativa descartada:** [ ]
- **Trade-off aceptado:** [ ]
- **Qué falta para el Hito 3:** [ ]

---

## Hito 3 · Persistencia y OWASP

**Fecha:** [DD/MM/AAAA]  
**Tag:** `v0.3-hito3`

- **Qué construí:** [resumen]
- **Decisión de diseño:** [esquema, transacción, migración]
- **Alternativa descartada:** [ ]
- **Trade-off aceptado:** [ ]
- **Qué falta para el Hito 4:** [ ]

---

## Hito 4 · Producto

**Fecha:** [DD/MM/AAAA]  
**Tag:** `v1.0-final`

- **Qué construí:** [resumen]
- **Decisión de diseño:** [SPA, Dockerfile, demo]
- **Alternativa descartada:** [ ]
- **Trade-off aceptado:** [ ]
- **Qué haría con una semana más:** [sin implementarlo]

---

## Uso de IA

| Hito | Consulta | Qué acepté | Qué corregí |
| :--- | :--- | :--- | :--- |
| 1 | Asistente de IA: estructura del sobre de error y validación de fecha no futura con Pydantic v2 | Manejadores de excepción y `field_validator` | Convertir los errores de Pydantic a `{campo, mensaje}` porque `exc.errors()` puede traer objetos no serializables |
| 2 | [ ] | [ ] | [ ] |
| 3 | [ ] | [ ] | [ ] |
| 4 | [ ] | [ ] | [ ] |
