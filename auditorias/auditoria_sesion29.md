# Bitácora de la Sesión 29 — Protección Anti-CSRF y Cookies HttpOnly / SameSite

**Materia:** Desarrollo de Aplicaciones Web (DAB-2201)  
**Docente Titular:** MCC. Iván Márquez Larios (`ijmarquezl`)  
**Estudiante:** Fernanda Palomo  
**Matrícula:** 23531112  
**Track:** Python/FastAPI  
**Fecha:** 01/12/2026

---

## 1. Resultado al que llegué

**Resultado esperado:** Tu protección CSRF se verá así

```text
==============================================================================
VERIFICACIÓN DEL RESULTADO · 4 casos · app.py
==============================================================================
✅ 01. El login emite una cookie HttpOnly y SameSite
✅ 02. El logout sin token se rechaza
✅ 03. El token CSRF se obtiene
✅ 04. El logout con token funciona
------------------------------------------------------------------------------
RESULTADO: 4/4 casos correctos. ¡Resultado logrado!
```

## 2. Criterios de aceptación

- [x] El login emite una cookie HttpOnly y SameSite → HTTP 200
- [x] El logout sin token se rechaza → HTTP 403
- [x] El token CSRF se obtiene → HTTP 200
- [x] El logout con token funciona → HTTP 204

## 3. Mi contrato C-R-E-O

| Elemento | Definición |
| :--- | :--- |
| **Contexto** | FastAPI 0.110+ en Python 3.10+, Pydantic v2, ejecutado en Google Colab; sesiones en memoria |
| **Rol** | Ingeniero de seguridad web especialista en CSRF y manejo seguro de cookies |
| **Especificación** | Usuario de prueba `ana`/`secreta`; `POST /api/login` → 200 con cookie `HttpOnly; SameSite=Lax`; credenciales incorrectas → 401; `GET /api/csrf` → 200 `{"csrf_token"}` ligado a la sesión; `POST /api/logout` exige `X-CSRF-Token` → 204 con token correcto, 403 sin token o con token incorrecto; comparación en tiempo constante |
| **Output** | Un único `app.py` con login, emisión del token y logout protegido |

### Prompt que utilicé

```text
CONTEXTO: API con FastAPI (Python 3.10+) y Pydantic v2 que usa autenticación por cookie de sesión. Colab; las pruebas se hacen por HTTP (sin HTTPS).

ROL: Actúa como ingeniero de seguridad web especialista en CSRF y manejo seguro de cookies.

ESPECIFICACIÓN:
1. Usuario de prueba: ana / secreta.
2. POST /api/login {"usuario", "password"} -> 200 y crea una sesión con id aleatorio (secrets); la cookie es HttpOnly y SameSite=Lax. Credenciales incorrectas -> 401.
3. Cada sesión tiene su propio token CSRF aleatorio guardado en el servidor.
4. GET /api/csrf -> 200 {"csrf_token": "..."} para la sesión actual (401 si no hay sesión).
5. POST /api/logout exige el encabezado X-CSRF-Token: sin token o con token incorrecto -> 403; correcto -> 204, borra la sesión y la cookie.
6. Comparar contraseña y token con hmac.compare_digest.

OUTPUT: Solo el código de app.py, con comentarios breves sobre cada atributo de la cookie.
```

## 4. Decisiones de diseño

- **Estructura:** un diccionario `SESIONES` en memoria (`id de sesión → {usuario, csrf}`). El id va en la cookie `HttpOnly`; el token CSRF **no** va en cookie, se entrega en el cuerpo de `/api/csrf` y el cliente lo reenvía en `X-CSRF-Token`.
- **Por qué funciona:** un sitio externo puede hacer que el navegador envíe la cookie, pero no puede **leer** la respuesta de `/api/csrf`, así que no conoce el token.
- **Decisiones fuera del contrato:** token distinto por sesión, comparación con `hmac.compare_digest` (evita ataques de tiempo), el logout borra la sesión del servidor y no solo la cookie, y sin sesión respondo 401 en `/api/csrf`.
- **Si fuera producción:** las sesiones irían en Redis o en la base (en memoria se pierden al reiniciar) y la contraseña con hash bcrypt.

## 5. Errores, hallazgos y correcciones

- **Lo que falló primero:** al principio dejé la cookie con `secure=True`, que es lo recomendado. Después del login, `GET /api/csrf` respondía **401**: el cliente de pruebas usa `http://` y una cookie `Secure` solo viaja por HTTPS, así que nunca se reenviaba. Para el cuaderno quedó `secure=False`, **con la nota de que en producción debe ir en `True`**.
- **Pruebas extra:**

  | Caso | Resultado |
  | :--- | :--- |
  | Logout con `X-CSRF-Token: falso` | 403 |
  | `GET /api/csrf` sin haber iniciado sesión | 401 |

- **Aprendizaje:** `SameSite=Lax` ya bloquea la mayoría de los POST desde otro sitio, pero el token CSRF es la segunda capa por si el navegador es viejo o la cookie se configura mal.

## 6. Evidencia

- **Commit:** (se agrega al hacer el commit)
- **Cuaderno ejecutado:** https://github.com/FernandaPalomo/tecnm-desarrollo-web/blob/main/laboratorios/sesion29/sesion29_laboratorio.ipynb
- **Presentación:** https://ijmarquezl.github.io/tecnm-desarrollo-web/presentaciones/sesion29.html

---
**Firma digital:** FernandaPalomo
