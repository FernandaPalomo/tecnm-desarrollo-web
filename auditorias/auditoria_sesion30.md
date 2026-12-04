# Bitácora de la Sesión 30 — Hito 3: API Persistente con ORM, Migraciones y Blindaje OWASP

**Materia:** Desarrollo de Aplicaciones Web (DAB-2201)  
**Docente Titular:** MCC. Iván Márquez Larios (`ijmarquezl`)  
**Estudiante:** Fernanda Palomo  
**Matrícula:** 23531112  
**Track:** Python/FastAPI  
**Fecha:** 01/12/2026

---

## 1. Resultado al que llegué

**Resultado esperado:** Tu Hito 3 completo se verá así

```text
==============================================================================
VERIFICACIÓN DEL RESULTADO · 5 casos · app.py
==============================================================================
✅ 01. Crear un libro persistente
✅ 02. Listar los libros persistidos
✅ 03. La búsqueda resiste inyección
✅ 04. CORS autoriza el origen permitido
✅ 05. El healthcheck responde
------------------------------------------------------------------------------
RESULTADO: 5/5 casos correctos. ¡Resultado logrado!

✅ Hay persistencia real
✅ CORS está configurado
------------------------------------------------------------------------------
RESULTADO: 2/2 comprobaciones correctas. ¡Resultado logrado!
```

## 2. Criterios de aceptación

- [x] Crear un libro persistente → HTTP 201
- [x] Listar los libros persistidos → HTTP 200
- [x] La búsqueda resiste inyección → HTTP 200
- [x] CORS autoriza el origen permitido → HTTP 200
- [x] El healthcheck responde → HTTP 200
- [x] Hay persistencia real
- [x] CORS está configurado

## 3. Mi contrato C-R-E-O

| Elemento | Definición |
| :--- | :--- |
| **Contexto** | FastAPI 0.110+ en Python 3.10+, Pydantic v2, ejecutado en Google Colab, SQLAlchemy 2.0 con SQLite (`biblioteca.db`) y `CORSMiddleware` |
| **Rol** | Ingeniero backend senior especialista en APIs persistentes y seguridad OWASP |
| **Especificación** | `POST /api/libros` `{titulo, anio}` → 201 persistido; `GET /api/libros` → 200 `{"libros": [...]}`; `GET /api/libros/buscar?titulo=` parametrizado (payload `' OR '1'='1` → `[]`); `GET /api/libros/{id}` → 200 o 404; CORS solo para `https://app.ejemplo.com`; `GET /health` → 200 `{"status": "ok"}` |
| **Output** | Un único `app.py` que integre las sesiones 23 a 28 |

### Prompt que utilicé

```text
CONTEXTO: Cierre del Hito 3. API con FastAPI (Python 3.10+), SQLAlchemy 2.0 (síncrono) y SQLite en biblioteca.db, Pydantic v2. El verificador borra la base y luego importa app.py. Colab.

ROL: Actúa como ingeniero backend senior especialista en APIs persistentes y seguridad OWASP.

ESPECIFICACIÓN:
1. Modelo Libro (id, titulo, anio) persistido con SQLAlchemy; las tablas existen al importar el módulo.
2. POST /api/libros {"titulo": 1-200 caracteres, "anio": 0-2100} -> 201 {"id", "titulo", "anio"}.
3. GET /api/libros -> 200 {"libros": [...]}.
4. GET /api/libros/buscar?titulo=... usa Libro.titulo.like(...) con parámetros y comodines escapados; el payload ' OR '1'='1 devuelve {"libros": []}.
5. GET /api/libros/{id} -> 200 o 404 (declarado después de /buscar).
6. CORSMiddleware solo para https://app.ejemplo.com, métodos GET/POST/OPTIONS.
7. GET /health -> 200 {"status": "ok"}.

OUTPUT: Solo el código de app.py, con esquemas Pydantic y comentarios breves.
```

## 4. Decisiones de diseño

- **Estructura:** integré en un solo archivo lo de las sesiones anteriores: modelo ORM (23), búsqueda parametrizada con `.like()` y comodines escapados (27), CORS con lista blanca (28) y el healthcheck.
- **Decisión fuera del contrato:** validé `titulo` (1 a 200) y `anio` (0 a 2100) con `Field`; un dato fuera de rango responde 422.
- **Persistencia:** las tablas se crean con `create_all` al importar porque el verificador no ejecuta el `lifespan` (lo descubrí en la sesión 25). En el proyecto real esto lo haría la migración de Alembic de la sesión 24.
- **Si otro equipo consumiera la API:** documentaría los errores 404/422 en OpenAPI y haría que `/health` también revise la conexión a la base, no solo responda `ok`.

## 5. Errores, hallazgos y correcciones

- **Lo que me pasó al integrar:** al principio dejé `GET /api/libros/{libro_id}` **antes** que `/api/libros/buscar`, y la búsqueda respondía:
  ```text
  422 {"detail":[{"type":"int_parsing","loc":["path","libro_id"],"msg":"Input should be a valid integer..."}]}
  ```
  FastAPI evalúa las rutas en orden y `"buscar"` caía en `{libro_id}`. Moví `/buscar` arriba.
- **Aprendizaje:** como dice la pista, al agregar una capa hay que volver a correr **todos** los casos; este error no aparecía en la sesión 27 porque ahí ya tenía el orden correcto.
- **Pendiente honesto:** el contrato dice que los libros "sobreviven al reinicio". Se guardan en `biblioteca.db`, pero el verificador no reinicia la app entre casos; esa parte no quedó probada de forma automática.

## 6. Evidencia

- **Commit:** (se agrega al hacer el commit)
- **Cuaderno ejecutado:** https://github.com/FernandaPalomo/tecnm-desarrollo-web/blob/main/laboratorios/sesion30/sesion30_laboratorio.ipynb
- **Presentación:** https://ijmarquezl.github.io/tecnm-desarrollo-web/presentaciones/sesion30.html

---
**Firma digital:** FernandaPalomo
