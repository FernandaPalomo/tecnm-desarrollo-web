# Bitácora de la Sesión 28 — Blindaje Web: Cross-Origin Resource Sharing (CORS)

**Materia:** Desarrollo de Aplicaciones Web (DAB-2201)  
**Docente Titular:** MCC. Iván Márquez Larios (`ijmarquezl`)  
**Estudiante:** Fernanda Palomo  
**Matrícula:** 23531112  
**Track:** Python/FastAPI  
**Fecha:** 01/12/2026

---

## 1. Resultado al que llegué

**Resultado esperado:** Tu CORS se verá así

```text
==============================================================================
VERIFICACIÓN DEL RESULTADO · 3 casos · app.py
==============================================================================
✅ 01. El origen autorizado recibe permiso
✅ 02. El preflight autoriza el método
✅ 03. Un origen desconocido no recibe permiso
------------------------------------------------------------------------------
RESULTADO: 3/3 casos correctos. ¡Resultado logrado!

✅ Se usa el middleware CORS
------------------------------------------------------------------------------
RESULTADO: 1/1 comprobaciones correctas. ¡Resultado logrado!
```

## 2. Criterios de aceptación

- [x] El origen autorizado recibe permiso → HTTP 200
- [x] El preflight autoriza el método → HTTP 200
- [x] Un origen desconocido no recibe permiso → HTTP 200
- [x] Se usa el middleware CORS

## 3. Mi contrato C-R-E-O

| Elemento | Definición |
| :--- | :--- |
| **Contexto** | FastAPI 0.110+ en Python 3.10+, Pydantic v2, ejecutado en Google Colab, `CORSMiddleware` de Starlette |
| **Rol** | Ingeniero de seguridad web especialista en CORS y políticas del navegador |
| **Especificación** | Lista blanca `https://app.ejemplo.com`; métodos `GET`, `POST`, `OPTIONS`; encabezados `Content-Type` y `Authorization`; preflight `OPTIONS` → 200 con `access-control-allow-methods`; origen no autorizado sin `access-control-allow-origin`; nunca `*` |
| **Output** | Un único `app.py` con el middleware y `GET`/`POST /api/libros` |

### Prompt que utilicé

```text
CONTEXTO: API con FastAPI (Python 3.10+) que consumirá un frontend publicado en https://app.ejemplo.com. Colab.

ROL: Actúa como ingeniero de seguridad web especialista en CORS y políticas del navegador.

ESPECIFICACIÓN:
1. Configura CORSMiddleware con allow_origins = ["https://app.ejemplo.com"] (lista blanca, prohibido "*").
2. allow_methods = GET, POST, OPTIONS y allow_headers = Content-Type, Authorization.
3. GET /api/libros -> 200 {"libros": [...]} y POST /api/libros -> 201 con validación del título.
4. El preflight OPTIONS desde el origen permitido responde 200 con los encabezados CORS.
5. Un origen distinto no debe recibir access-control-allow-origin.

OUTPUT: Solo el código de app.py, con comentarios breves sobre cada opción del middleware.
```

## 4. Decisiones de diseño

- **Estructura:** `CORSMiddleware` con una constante `ORIGENES_PERMITIDOS`, para que agregar otro frontend sea cambiar una sola línea.
- **Decisiones fuera del contrato:** `allow_credentials=False`, porque esta API no usa cookies (si las usara, `"*"` ni siquiera estaría permitido por el navegador), y `max_age=600` para que el navegador no repita el preflight en cada petición.
- **Validación:** el `POST` valida `titulo` (1 a 200 caracteres) con Pydantic.
- **Si otro equipo consumiera la API:** la lista de orígenes se leería de una variable de entorno (como en la sesión 32), no escrita en el código.

## 5. Errores, hallazgos y correcciones

- **Hallazgo importante: CORS no es una barrera del servidor.** Probé desde un origen no autorizado:

  | Petición desde `https://sitio-malicioso.com` | Resultado |
  | :--- | :--- |
  | Preflight `OPTIONS` (método POST) | **400** `Disallowed CORS origin` |
  | `POST /api/libros` directo (sin preflight) | **201**, el libro **sí se creó**, solo que sin `access-control-allow-origin` |
  | Preflight con método `DELETE` desde el origen permitido | **400** `Disallowed CORS method` |

- **Aprendizaje:** CORS solo le dice al **navegador** si puede entregar la respuesta a JavaScript. Un cliente como `curl` o `httpx` ignora CORS por completo, así que las rutas que modifican datos necesitan autenticación aparte (sesiones 21 y 29).
- **Lo que el verificador no detecta:** el caso 3 solo revisa que el encabezado no contenga `sitio-malicioso`; una configuración con `allow_origins=["*"]` fallaría el caso 1, pero un `allow_origin_regex` mal escrito podría pasar. Conviene revisar la configuración, no solo los casos.

## 6. Evidencia

- **Commit:** (se agrega al hacer el commit)
- **Cuaderno ejecutado:** https://github.com/FernandaPalomo/tecnm-desarrollo-web/blob/main/laboratorios/sesion28/sesion28_laboratorio.ipynb
- **Presentación:** https://ijmarquezl.github.io/tecnm-desarrollo-web/presentaciones/sesion28.html

---
**Firma digital:** FernandaPalomo
