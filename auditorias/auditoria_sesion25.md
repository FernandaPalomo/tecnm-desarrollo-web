# Bitácora de la Sesión 25 — Consultas Complejas, Joins y Carga Ansiosa (Eager Loading)

**Materia:** Desarrollo de Aplicaciones Web (DAB-2201)  
**Docente Titular:** MCC. Iván Márquez Larios (`ijmarquezl`)  
**Estudiante:** Fernanda Palomo  
**Matrícula:** 23531112  
**Track:** Python/FastAPI  
**Fecha:** 01/12/2026

---

## 1. Resultado al que llegué

**Resultado esperado:** Tu consulta ansiosa se verá así

```text
==============================================================================
VERIFICACIÓN DEL RESULTADO · 3 casos · app.py
==============================================================================
✅ 01. Los autores llegan con sus libros
✅ 02. Un autor concreto trae sus libros
✅ 03. El listado de libros sigue disponible
------------------------------------------------------------------------------
RESULTADO: 3/3 casos correctos. ¡Resultado logrado!

✅ Se usa carga ansiosa
------------------------------------------------------------------------------
RESULTADO: 1/1 comprobaciones correctas. ¡Resultado logrado!
```

## 2. Criterios de aceptación

- [x] Los autores llegan con sus libros → HTTP 200
- [x] Un autor concreto trae sus libros → HTTP 200
- [x] El listado de libros sigue disponible → HTTP 200
- [x] Se usa carga ansiosa

## 3. Mi contrato C-R-E-O

| Elemento | Definición |
| :--- | :--- |
| **Contexto** | FastAPI 0.110+ en Python 3.10+, Pydantic v2, ejecutado en Google Colab, SQLAlchemy 2.0 síncrono con SQLite (`biblioteca.db`) |
| **Rol** | Ingeniero backend senior especialista en ORM y rendimiento de consultas |
| **Especificación** | Modelos `Autor` 1:N `Libro`; semilla exacta (García Márquez → «Cien años de soledad», Cortázar → «Rayuela»); `GET /api/autores` → 200 `{"autores": [...]}` con libros anidados; `GET /api/autores/{id}` → 200 o 404; `GET /api/libros` → 200 `{"libros": [...]}`; carga ansiosa con `selectinload` |
| **Output** | Un único `app.py` con modelos, esquemas Pydantic y rutas |

### Prompt que utilicé

```text
CONTEXTO: API con FastAPI (Python 3.10+), SQLAlchemy 2.0 (síncrono) y SQLite en biblioteca.db. Pydantic v2. Se ejecuta en Colab y el verificador borra la base antes de importar app.py.

ROL: Actúa como ingeniero backend senior especialista en ORM y rendimiento de consultas.

ESPECIFICACIÓN:
1. Modelos Autor (id, nombre) y Libro (id, titulo, autor_id) con relación uno a muchos.
2. Al importar el módulo se crean las tablas y se siembra exactamente: autor 1 "Gabriel García Márquez" con libro 1 "Cien años de soledad"; autor 2 "Julio Cortázar" con libro 2 "Rayuela". La siembra no se duplica.
3. GET /api/autores -> 200 {"autores": [{"id", "nombre", "libros": [{"id", "titulo"}]}]}.
4. GET /api/autores/{id} -> 200 con el autor y sus libros, o 404 si no existe.
5. GET /api/libros -> 200 {"libros": [...]}.
6. Las consultas de autores deben usar selectinload(Autor.libros) para evitar N+1.

OUTPUT: Solo el código de app.py, con esquemas Pydantic de salida y comentarios breves.
```

## 4. Decisiones de diseño

- **Estructura:** un solo `app.py` con modelos, esquemas de salida (`AutorOut`, `LibroOut`) y tres rutas. Los esquemas evitan devolver objetos ORM directamente y controlan qué campos salen.
- **Decisión fuera del contrato:** la semilla se hace al **importar** el módulo y no en un `lifespan`, porque el verificador crea `TestClient(app)` sin `with` y entonces el `lifespan` nunca corre (ver sección 5). La semilla revisa si ya hay autores para no duplicarse.
- **Validación:** `autor_id` llega tipado como `int` en la ruta, así que FastAPI responde 422 si no es número; si no existe, regreso 404.
- **Si otro equipo consumiera la API:** agregaría paginación a `/api/autores`, porque con carga ansiosa un autor con cientos de libros haría la respuesta muy pesada.

## 5. Errores, hallazgos y correcciones

- **Lo que falló primero:** puse la creación de tablas y la semilla en un `lifespan` y el primer caso dio **HTTP 500**. El motivo es que `TestClient` sin `with` no ejecuta el arranque, así que la tabla no existía. Lo moví al nivel del módulo.
- **Comprobación del N+1:** conté las consultas SQL con un `event.listen(engine, "before_cursor_execute")`:

  | Versión | Consultas para `GET /api/autores` |
  | :--- | :--- |
  | Con `selectinload` | 2 (autores + todos los libros) |
  | Sin carga ansiosa | 3 (autores + 1 por cada autor) |

  Con 2 autores la diferencia es pequeña, pero sin carga ansiosa crece a N+1 consultas; con `selectinload` siempre son 2.
- **La próxima vez:** usaría el mismo contador de consultas como prueba automática, porque el verificador solo busca la palabra `selectinload` en el archivo y no mide si de verdad se evita el N+1.

## 6. Evidencia

- **Commit:** (se agrega al hacer el commit)
- **Cuaderno ejecutado:** https://github.com/FernandaPalomo/tecnm-desarrollo-web/blob/main/laboratorios/sesion25/sesion25_laboratorio.ipynb
- **Presentación:** https://ijmarquezl.github.io/tecnm-desarrollo-web/presentaciones/sesion25.html

---
**Firma digital:** FernandaPalomo
