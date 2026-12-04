# Bitácora de la Sesión 26 — Transacciones ACID, Aislamiento y Rollback

**Materia:** Desarrollo de Aplicaciones Web (DAB-2201)  
**Docente Titular:** MCC. Iván Márquez Larios (`ijmarquezl`)  
**Estudiante:** Fernanda Palomo  
**Matrícula:** 23531112  
**Track:** Python/FastAPI  
**Fecha:** 01/12/2026

---

## 1. Resultado al que llegué

**Resultado esperado:** Tu préstamo transaccional se verá así

```text
==============================================================================
VERIFICACIÓN DEL RESULTADO · 5 casos · app.py
==============================================================================
✅ 01. El libro inicia con un ejemplar
✅ 02. El primer préstamo se completa
✅ 03. El stock quedó en cero
✅ 04. El segundo préstamo falla con 409
✅ 05. El stock no quedó negativo
------------------------------------------------------------------------------
RESULTADO: 5/5 casos correctos. ¡Resultado logrado!

✅ La operación usa una transacción
------------------------------------------------------------------------------
RESULTADO: 1/1 comprobaciones correctas. ¡Resultado logrado!
```

## 2. Criterios de aceptación

- [x] El libro inicia con un ejemplar → HTTP 200
- [x] El primer préstamo se completa → HTTP 201
- [x] El stock quedó en cero → HTTP 200
- [x] El segundo préstamo falla con 409 → HTTP 409
- [x] El stock no quedó negativo → HTTP 200
- [x] La operación usa una transacción

## 3. Mi contrato C-R-E-O

| Elemento | Definición |
| :--- | :--- |
| **Contexto** | FastAPI 0.110+ en Python 3.10+, Pydantic v2, ejecutado en Google Colab, `sqlite3` de la biblioteca estándar sobre `biblioteca.db` |
| **Rol** | Ingeniero backend senior especialista en transacciones y consistencia de datos |
| **Especificación** | Libro 1 «Rayuela» con 1 ejemplar; `POST /api/prestamos` `{libro_id, usuario}` → 201 `{id, libro_id, usuario, quedan}`; sin ejemplares → 409 sin tocar el stock; libro inexistente → 404; `GET /api/libros/{id}` → 200 con `ejemplares`; descuento y registro en una sola transacción con `commit`/`rollback`; `CHECK (ejemplares >= 0)` |
| **Output** | Un único `app.py` con las tablas, la semilla y las rutas |

### Prompt que utilicé

```text
CONTEXTO: API con FastAPI (Python 3.10+) y SQLite (biblioteca.db) usando el módulo sqlite3. Pydantic v2. Colab.

ROL: Actúa como ingeniero backend senior especialista en transacciones y consistencia de datos.

ESPECIFICACIÓN:
1. Tablas libros (id, titulo, ejemplares con CHECK >= 0) y prestamos (id, libro_id, usuario). Semilla: libro 1 "Rayuela" con 1 ejemplar.
2. POST /api/prestamos recibe {"libro_id": int, "usuario": str}.
3. Dentro de UNA transacción: descontar un ejemplar solo si ejemplares > 0 y registrar el préstamo; si todo sale bien, commit.
4. Si no hay ejemplares responde 409 y hace rollback (el stock no cambia). Si el libro no existe, 404.
5. Respuesta 201: {"id", "libro_id", "usuario", "quedan"}.
6. GET /api/libros/{id} -> 200 {"id", "titulo", "ejemplares"} o 404.
7. Nunca puede quedar stock negativo ni un préstamo sin descuento, aunque lleguen peticiones al mismo tiempo.

OUTPUT: Solo el código de app.py, con comentarios breves en los puntos de commit y rollback.
```

## 4. Decisiones de diseño

- **Estructura:** `sqlite3` directo para controlar la transacción a mano: `BEGIN IMMEDIATE` → `UPDATE` condicional → `INSERT` → `commit`. Si algo falla, `rollback`.
- **Decisión clave:** el descuento es `UPDATE ... SET ejemplares = ejemplares - 1 WHERE id = ? AND ejemplares > 0`. La validación y la escritura son **la misma instrucción**, así que no hay un hueco entre "revisar" y "descontar" donde otra petición pueda colarse.
- **Fuera del contrato:** distinguí 404 (el libro no existe) de 409 (existe pero no hay ejemplares), y agregué el `CHECK (ejemplares >= 0)` en la tabla como segunda barrera. Un error de base de datos responde 503 en lugar de un 500 sin control.
- **Si otro equipo consumiera la API:** agregaría `GET /api/prestamos` y la devolución del libro, que también tendría que ser transaccional.

## 5. Errores, hallazgos y correcciones

- **El verificador prueba las peticiones una por una**, entonces no comprueba lo más importante de una transacción: qué pasa si llegan varias al mismo tiempo. Lo probé con 10 hilos contra un libro con 3 ejemplares:
  ```text
  10 hilos, 3 ejemplares: [201, 201, 201, 409, 409, 409, 409, 409, 409, 409]
  GET /api/libros/1 -> {'id': 1, 'titulo': 'Rayuela', 'ejemplares': 0}
  ```
  Exactamente 3 préstamos y el stock en 0, nunca negativo.
- **Caso extra:** `libro_id: 99` responde **404**, no 409 ni 500.
- **Aprendizaje:** si se hace `SELECT ejemplares`, se valida en Python y luego se hace el `UPDATE`, dos peticiones pueden leer "1 ejemplar" al mismo tiempo. Por eso la condición tiene que ir dentro del `UPDATE` (o con `BEGIN IMMEDIATE`).
- **La próxima vez:** agregaría la prueba de concurrencia al cuaderno desde el inicio.

## 6. Evidencia

- **Commit:** (se agrega al hacer el commit)
- **Cuaderno ejecutado:** https://github.com/FernandaPalomo/tecnm-desarrollo-web/blob/main/laboratorios/sesion26/sesion26_laboratorio.ipynb
- **Presentación:** https://ijmarquezl.github.io/tecnm-desarrollo-web/presentaciones/sesion26.html

---
**Firma digital:** FernandaPalomo
