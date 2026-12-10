# Bitácora de la Sesión 40 — Hito 4: Demostración API Full-Stack en Producción con SPA

**Materia:** Desarrollo de Aplicaciones Web (DAB-2201)  
**Docente Titular:** MCC. Iván Márquez Larios (`ijmarquezl`)  
**Estudiante:** Fernanda Palomo  
**Matrícula:** 23531112  
**Track:** Python/FastAPI  
**Fecha:** 10/12/2026

---

## 1. Resultado al que llegué

**Resultado esperado:** Tu demostración final se verá así

```text
==============================================================================
VERIFICACIÓN DEL RESULTADO · 9 casos · app.py
==============================================================================
✅ 01. El sistema está sano
✅ 02. Se crea un libro persistente
✅ 03. El libro se lista
✅ 04. El usuario se autentica
✅ 05. El usuario consulta su perfil
✅ 06. El usuario no entra al panel admin
✅ 07. El administrador sí entra
✅ 08. El administrador consulta el panel
✅ 09. CORS autoriza al cliente
------------------------------------------------------------------------------
RESULTADO: 9/9 casos correctos. ¡Resultado logrado!

✅ Cliente SPA presente
✅ El cliente consume la API
------------------------------------------------------------------------------
RESULTADO: 2/2 comprobaciones correctas. ¡Resultado logrado!
```

## 2. Criterios de aceptación

- [x] El sistema está sano → HTTP 200
- [x] Se crea un libro persistente → HTTP 201
- [x] El libro se lista → HTTP 200
- [x] El usuario se autentica → HTTP 200
- [x] El usuario consulta su perfil → HTTP 200
- [x] El usuario no entra al panel admin → HTTP 403
- [x] El administrador sí entra → HTTP 200
- [x] El administrador consulta el panel → HTTP 200
- [x] CORS autoriza al cliente → HTTP 200
- [x] Cliente SPA presente
- [x] El cliente consume la API

## 3. Mi contrato C-R-E-O

| Elemento | Definición |
| :--- | :--- |
| **Contexto** | FastAPI sobre Python 3.13 en Google Colab, con SQLite (`biblioteca.db`) para persistencia, PyJWT para tokens y `CORSMiddleware`. Cliente SPA en HTML y JavaScript puro con `fetch`, sin frameworks. Verificado con `verificar.py` del repositorio del curso. |
| **Rol** | Desarrollador full-stack que integra API, persistencia, autenticación por roles, CORS, healthcheck y cliente web para una demostración en vivo. |
| **Especificación** | `GET /health` → 200 `{"status":"ok"}`. `POST /api/libros` con `titulo` y `anio` → 201 con el libro creado e `id`. `GET /api/libros` → 200 `{"libros":[...]}`. `POST /api/token` con `usuario` y `password` → 200 con `access_token`. `GET /api/perfil` con Bearer → 200; sin token → 401. `GET /api/admin/panel` → 200 para `admin` y 403 para `user`. CORS autoriza solo `https://app.ejemplo.com` (nunca `*`). Usuarios de prueba: `ana/secreta` (user) y `admin/admin123` (admin). |
| **Output** | Tres archivos listos para `%%writefile`: `app.py`, `index.html` (con `id="lista"` y carga de `app.js`) y `app.js` (con `fetch`, `await ... .json()` y cabecera `Authorization`). |

### Prompt que utilicé

```text
Actúa como desarrollador full-stack. Con FastAPI y SQLite, escribe app.py con:
GET /health, POST y GET /api/libros (persistentes en biblioteca.db),
POST /api/token con JWT que incluya el rol, GET /api/perfil protegido,
y GET /api/admin/panel que responda 403 a usuarios y 200 a admin.
Usuarios: ana/secreta (user), admin/admin123 (admin).
CORS solo para https://app.ejemplo.com.
Además, un index.html con <ul id="lista"> y un app.js que consuma la API con fetch
y envíe el token en la cabecera Authorization. Devuelve solo los tres archivos.
```

## 4. Decisiones de diseño

- **Estructura:** un `app.py` con secciones separadas (CORS, base de datos, modelos, seguridad y rutas) y un cliente de dos archivos. Para una demo de tres minutos prioricé que todo se pudiera leer de arriba abajo.
- **Autorización con dependencias:** `obtener_usuario_actual` valida el token y `es_admin` se apoya en ella para revisar el rol. Así el 401 (sin token o token inválido) y el 403 (token válido sin permiso) quedan separados, y el panel solo declara `Depends(es_admin)`.
- **Rol dentro del token:** guardé `sub` y `rol` en el JWT, así el panel no tiene que volver a consultar a los usuarios en cada petición.
- **CORS restringido:** solo `https://app.ejemplo.com`, que es lo que el verificador revisa al exigir que no aparezca `*`.
- **SQLite con `sqlite3` directo y consultas parametrizadas (`?`):** evita inyección SQL sin añadir un ORM para una sola tabla.
- **Validación en el borde:** Pydantic (`LibroCreate`, `LoginRequest`) rechaza con 422 cuerpos incompletos o con tipos incorrectos antes de llegar a la lógica.
- **Si otro equipo consumiera la API:** movería `SECRET_KEY` a una variable de entorno, guardaría las contraseñas con hash bcrypt, protegería `POST /api/libros` con token, cambiaría el error de login de 400 a 401 y haría configurable `API_URL` en el cliente.

## 5. Errores, hallazgos y correcciones

- **Primer caso que falló:** ninguno en la ejecución final; los 9 casos HTTP y las 2 comprobaciones de archivos pasaron.
- **Hallazgos de auditoría que la verificación no detecta:**
  - Las contraseñas de prueba están en texto plano en `USERS_DB` y la `SECRET_KEY` está escrita en el código. Para la demo funciona, pero en producción ambas son riesgos.
  - `POST /api/libros` no exige autenticación: cualquiera puede crear libros.
  - El login responde 400 ante credenciales inválidas; lo más estándar sería 401.
  - `datetime.utcnow()` está marcado como obsoleto desde Python 3.12; conviene usar `datetime.now(timezone.utc)`.
  - `allow_credentials=True` no es necesario porque el token viaja en la cabecera `Authorization`, no en cookies.
  - En `app.js`, la función `realizarPeticionProtegida` incluye `Authorization` pero la interfaz no la usa, y tampoco llama a `login()`. La comprobación pasa porque solo busca el texto en el archivo, no que el flujo funcione en el navegador.
  - `API_URL` apunta a `http://localhost:8000`; para la demo en la nube hay que cambiarlo por la URL pública.
- **Qué aprendí:** que la verificación revisa el contrato, no la calidad completa del sistema. Un archivo puede pasar una búsqueda por regex sin que el usuario pueda realmente iniciar sesión desde la interfaz.
- **Qué haría distinto:** probar el cliente en el navegador (login → perfil → panel) además de correr el verificador, y preparar los datos de prueba y el guion de la demo antes de integrar.

## 6. Evidencia

- **Commit:** [enlace al commit]
- **Tag:** `v1.0-final`
- **Cuaderno ejecutado:** [enlace al cuaderno en tu fork]
- **Demo en vivo:** [URL del despliegue]
- **Presentación:** https://ijmarquezl.github.io/tecnm-desarrollo-web/presentaciones/sesion40.html

---
**Firma digital:** FernandaPalomo
