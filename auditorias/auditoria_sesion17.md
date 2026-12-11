# Bitácora de la Sesión 17 — Control de Acceso Basado en Roles (RBAC)

**Materia:** Desarrollo de Aplicaciones Web (DAB-2201)  
**Docente Titular:** MCC. Iván Márquez Larios (`ijmarquezl`)  
**Estudiante:** Fernanda Palomo  
**Matrícula:** 23531112  
**Track:** Python/FastAPI  
**Fecha:** 11/12/2026

---

## 1. Resultado al que llegué

**Resultado esperado:** Tus respuestas de autorización se verán así

Implementé autenticación con JWT y autorización por roles en FastAPI. El administrador entra al panel, el usuario normal recibe 403, una petición sin token recibe 401 y el perfil funciona para cualquier usuario autenticado. La verificación quedó en verde con 6/6 casos.

```text
==============================================================================
VERIFICACIÓN DEL RESULTADO · 6 casos · app.py
==============================================================================
✅ 01. El administrador obtiene su token
✅ 02. El usuario normal obtiene su token
✅ 03. El admin entra al panel
✅ 04. El usuario normal recibe 403
✅ 05. Sin token recibe 401
✅ 06. El perfil funciona para el usuario normal
------------------------------------------------------------------------------
RESULTADO: 6/6 casos correctos. ¡Resultado logrado!
```

## 2. Criterios de aceptación

- [x] El administrador obtiene su token → HTTP 200
- [x] El usuario normal obtiene su token → HTTP 200
- [x] El admin entra al panel → HTTP 200
- [x] El usuario normal recibe 403 → HTTP 403
- [x] Sin token recibe 401 → HTTP 401
- [x] El perfil funciona para el usuario normal → HTTP 200

### Matriz rol → permiso

| Ruta | Sin token | Rol `user` | Rol `admin` |
| :--- | :---: | :---: | :---: |
| `POST /api/token` | ✅ 200 (con credenciales válidas) | ✅ 200 | ✅ 200 |
| `GET /api/perfil` | ❌ 401 | ✅ 200 | ✅ 200 |
| `GET /api/admin/panel` | ❌ 401 | ❌ 403 | ✅ 200 |

## 3. Mi contrato C-R-E-O

| Elemento | Definición |
| :--- | :--- |
| **Contexto** | FastAPI en Google Colab con Python 3.13, JWT firmado con `python-jose` (HS256) y usuarios simulados en memoria. El archivo debe llamarse `app.py` y pasar el verificador del curso. |
| **Rol** | Desarrollador backend especializado en seguridad de APIs y control de acceso. |
| **Especificación** | `POST /api/token` recibe `{usuario, password}` y devuelve `access_token` con `sub` y `rol` en los claims (401 si las credenciales son incorrectas). `GET /api/admin/panel` responde `{"panel":"admin"}` solo para `admin`, 403 para `user` y 401 sin token. `GET /api/perfil` devuelve `{usuario, rol}` para cualquier usuario autenticado. Usuarios: `admin/admin123` (admin) y `ana/secreta` (user). |
| **Output** | Un solo archivo `app.py` completo, sin explicaciones fuera del código, con comentarios breves. |

### Prompt que utilicé

```text
Actúa como desarrollador backend especializado en seguridad de APIs.
Contexto: FastAPI en Google Colab (Python 3.13), JWT con python-jose (HS256),
usuarios en memoria. El archivo se llama app.py.
Especificación:
- POST /api/token recibe {"usuario", "password"} y devuelve {"access_token", "token_type"}.
  El token debe incluir el usuario (sub) y el rol en sus claims. Credenciales incorrectas → 401.
- GET /api/admin/panel responde 200 {"panel":"admin"} solo para rol admin,
  403 para un usuario autenticado sin ese rol y 401 si no hay token.
- GET /api/perfil responde 200 {"usuario", "rol"} para cualquier usuario autenticado.
- Usuarios de prueba: admin/admin123 (admin) y ana/secreta (user).
Separa la autenticación (¿quién eres?) de la autorización (¿tu rol alcanza?).
Output: solo el código completo de app.py con comentarios breves.
```

## 4. Decisiones de diseño

- **¿Qué estructura elegiste y por qué?**
  Separé la seguridad en dos dependencias. `get_current_user_claims` solo autentica: decodifica el token y, si falta o es inválido, responde 401. `require_role("admin")` se apoya en la anterior y solo autoriza: si el rol no coincide, responde 403. Así cada pregunta tiene su propio código HTTP y no se mezclan. Además, `require_role` recibe el rol como parámetro, por lo que se puede reutilizar en otras rutas sin repetir código.

- **¿Qué validaste en el borde de la API y qué dejaste a la lógica de negocio?**
  En el borde validé la forma del login con un modelo de Pydantic (`LoginRequest`) y la presencia y validez del token con `HTTPBearer`. También verifico que el token traiga `sub` y `rol`; si falta alguno, lo trato como token inválido (401). La comprobación de credenciales y la decisión de qué rol puede entrar a cada ruta quedaron en la lógica de la aplicación.

- **¿Qué cambiarías si mañana otro equipo consumiera tu API?**
  Guardaría las contraseñas con hash bcrypt (`passlib` ya está instalado) en lugar de texto plano, movería la `SECRET_KEY` a una variable de entorno, usaría una base de datos real en vez de un diccionario y cambiaría `datetime.utcnow()`, que está obsoleto en Python 3.12+, por `datetime.now(timezone.utc)`. También documentaría la matriz de permisos para que el otro equipo sepa qué esperar de cada ruta.

## 5. Errores, hallazgos y correcciones

- **¿Qué caso de la verificación falló primero?**
  Al ejecutar la verificación apareció que faltaba el módulo `python-jose`, por lo que agregué en la celda una comprobación que lo instala si no está disponible. Después de eso, los 6 casos pasaron.

- **¿Qué aprendiste al corregirlo?**
  Que el entorno también forma parte del resultado: el código puede estar bien y aun así fallar si las dependencias no están cargadas. También reforcé la diferencia entre 401 y 403: el 401 significa que no sé quién eres, y el 403 que sí sé quién eres pero tu rol no alcanza. Un hallazgo importante es que `HTTPBearer` decide qué código devolver cuando no hay token; en versiones anteriores de FastAPI devolvía 403 en ese caso, así que conviene verificarlo siempre con pruebas y no darlo por hecho.

- **¿Qué harías distinto la próxima vez?**
  Revisaría primero las dependencias del entorno antes de correr la verificación y escribiría las pruebas de 401 y 403 desde el inicio, porque son justo los casos donde es más fácil confundir autenticación con autorización.

## 6. Evidencia

- **Commit:** [enlace al commit]
- **Cuaderno ejecutado:** [enlace al cuaderno en tu fork]
- **Presentación:** https://ijmarquezl.github.io/tecnm-desarrollo-web/presentaciones/sesion17.html

---
**Firma digital:** FernandaPalomo
