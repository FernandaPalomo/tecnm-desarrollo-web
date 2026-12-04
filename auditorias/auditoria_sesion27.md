# Bitácora de la Sesión 27 — Blindaje OWASP: Prevención Total de SQL Injection (SQLi)

**Materia:** Desarrollo de Aplicaciones Web (DAB-2201)  
**Docente Titular:** MCC. Iván Márquez Larios (`ijmarquezl`)  
**Estudiante:** Fernanda Palomo  
**Matrícula:** 23531112  
**Track:** Python/FastAPI  
**Fecha:** 01/12/2026

---

## 1. Resultado al que llegué

**Resultado esperado:** Tu búsqueda segura se verá así

```text
==============================================================================
VERIFICACIÓN DEL RESULTADO · 3 casos · app.py
==============================================================================
✅ 01. Una búsqueda normal encuentra un libro
✅ 02. El payload de inyección no devuelve toda la tabla
✅ 03. El acceso por id sigue funcionando
------------------------------------------------------------------------------
RESULTADO: 3/3 casos correctos. ¡Resultado logrado!

✅ La consulta usa parámetros
------------------------------------------------------------------------------
RESULTADO: 1/1 comprobaciones correctas. ¡Resultado logrado!
```

## 2. Criterios de aceptación

- [x] Una búsqueda normal encuentra un libro → HTTP 200
- [x] El payload de inyección no devuelve toda la tabla → HTTP 200
- [x] El acceso por id sigue funcionando → HTTP 200
- [x] La consulta usa parámetros

## 3. Mi contrato C-R-E-O

| Elemento | Definición |
| :--- | :--- |
| **Contexto** | FastAPI 0.110+ en Python 3.10+, Pydantic v2, ejecutado en Google Colab, `sqlite3` sobre `biblioteca.db` |
| **Rol** | Ingeniero de seguridad web especialista en OWASP Top 10 (inyección SQL) |
| **Especificación** | Semilla: «Cien años de soledad» (id 1) y «Rayuela» (id 2); `GET /api/libros/buscar?titulo=` → 200 `{"libros": [...]}` por coincidencia con `LIKE ?`; el payload `' OR '1'='1` devuelve lista vacía; `GET /api/libros/{id}` → 200 o 404; `titulo` de 1 a 100 caracteres (422 si no) |
| **Output** | Un único `app.py`; ninguna consulta armada con f-strings ni concatenación |

### Prompt que utilicé

```text
CONTEXTO: API con FastAPI (Python 3.10+) y SQLite (biblioteca.db) usando sqlite3. Colab.

ROL: Actúa como ingeniero de seguridad web especialista en OWASP Top 10 (inyección SQL).

ESPECIFICACIÓN:
1. Tabla libros (id, titulo) con la semilla: 1 "Cien años de soledad", 2 "Rayuela".
2. GET /api/libros/buscar?titulo=texto busca por coincidencia parcial y responde 200 {"libros": [{"id", "titulo"}]}.
3. La consulta usa marcadores ? (parámetros); nunca concatenación, f-strings ni format en el SQL.
4. El parámetro titulo es obligatorio, de 1 a 100 caracteres.
5. Los comodines % y _ que escriba el usuario se buscan como texto literal.
6. El payload ' OR '1'='1 debe devolver {"libros": []}.
7. GET /api/libros/{id} -> 200 o 404. La ruta /buscar se declara antes que /{id}.

OUTPUT: Solo el código de app.py, con comentarios breves.
```

## 4. Decisiones de diseño

- **Estructura:** `sqlite3` con `?` en todas las consultas, incluida la de `/{id}`. El texto del usuario viaja como **dato** y nunca forma parte del SQL.
- **Decisión fuera del contrato:** escapar los comodines de `LIKE` (`%` y `_`) con `ESCAPE '\'`. Sin esto no hay inyección, pero buscar `%` devuelve toda la tabla.
- **Validación en el borde:** `titulo` es obligatorio y de 1 a 100 caracteres (`Query(min_length=1, max_length=100)`); si no, FastAPI responde 422 antes de tocar la base.
- **Orden de rutas:** `/api/libros/buscar` va antes de `/api/libros/{libro_id}`; al revés, FastAPI intenta convertir `"buscar"` a entero y responde 422.

## 5. Errores, hallazgos y correcciones

- **Demostración del ataque:** escribí una versión vulnerable con f-string (`... LIKE '%{titulo}%'`) solo para comparar:

  | Búsqueda | Vulnerable (f-string) | Mi versión (`?`) |
  | :--- | :--- | :--- |
  | `' OR '1'='1` | devuelve **los 2 libros** | `[]` |
  | `%` (sin escapar comodines) | devuelve los 2 libros | `[]` |

- **Aprendizaje:** el payload cierra la comilla y agrega `OR '1'='1`, que siempre es verdadero. Con `?`, SQLite busca literalmente el texto `' OR '1'='1` dentro del título y no lo encuentra.
- **Lo que el verificador no revisa:** su comprobación de archivo solo busca un patrón como `?` o `select(` en el código, así que una versión vulnerable que tuviera un `?` en otra parte también pasaría. La prueba que cuenta es la del payload.

## 6. Evidencia

- **Commit:** (se agrega al hacer el commit)
- **Cuaderno ejecutado:** https://github.com/FernandaPalomo/tecnm-desarrollo-web/blob/main/laboratorios/sesion27/sesion27_laboratorio.ipynb
- **Presentación:** https://ijmarquezl.github.io/tecnm-desarrollo-web/presentaciones/sesion27.html

---
**Firma digital:** FernandaPalomo
