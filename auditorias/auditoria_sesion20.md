# Bitácora de la Sesión 20 — Hito 2: API con Inyección de Dependencias, Auth JWT y RBAC

**Materia:** Desarrollo de Aplicaciones Web (DAB-2201)  
**Docente Titular:** MCC. Iván Márquez Larios (`ijmarquezl`)  
**Estudiante:** Fernanda de Jesús Pat Palomo  
**Matrícula:** 23531112  
**Track:** Python/FastAPI  
**Fecha:** 06/12/2026

---

## 1. Resultado al que llegué

**Resultado esperado:** Tu Hito 2 completo se verá así

Logré que la API pasara los 7 casos de la verificación: registro, login, perfil, bloqueo del panel admin para un usuario normal, token del administrador, acceso al panel como admin y rechazo sin token.

```text
==============================================================================
VERIFICACIÓN DEL RESULTADO · 7 casos · app.py
==============================================================================
✅ 01. Registro sin filtrar contraseñas
✅ 02. Login del usuario registrado
✅ 03. El usuario accede a su perfil
✅ 04. El usuario no entra al panel admin
✅ 05. El administrador obtiene su token
✅ 06. El administrador entra al panel
✅ 07. Sin token no hay acceso
------------------------------------------------------------------------------
RESULTADO: 7/7 casos correctos. ¡Resultado logrado!
```

## 2. Criterios de aceptación

- [x] Registro sin filtrar contraseñas → HTTP 201
- [x] Login del usuario registrado → HTTP 200
- [x] El usuario accede a su perfil → HTTP 200
- [x] El usuario no entra al panel admin → HTTP 403
- [x] El administrador obtiene su token → HTTP 200
- [x] El administrador entra al panel → HTTP 200
- [x] Sin token no hay acceso → HTTP 401

## 3. Mi contrato C-R-E-O

| Elemento | Definición |
| :--- | :--- |
| **Contexto** | FastAPI con Python 3.13 en Google Colab. Dependencias: `passlib[bcrypt]` para hashear contraseñas y `python-jose` para JWT. Los usuarios se guardan en un diccionario en memoria, con el administrador `admin/admin123` precargado. |
| **Rol** | Desarrolladora backend senior especializada en seguridad de APIs con FastAPI. |
| **Especificación** | `POST /api/registro` (201, rol `user`, sin devolver contraseña ni hash). `POST /api/token` (200 con JWT que incluye `sub` y `rol`; 401 si las credenciales son incorrectas). `GET /api/perfil` (Bearer, 200 para cualquier usuario autenticado; 401 sin token). `GET /api/admin/panel` (solo rol `admin`; 403 para usuario normal; 401 sin token). |
| **Output** | Un solo archivo `app.py` completo y ejecutable, con comentarios breves. |

### Prompt que utilicé

```text
Contexto: Estoy haciendo una API con FastAPI en Python 3.13 dentro de Google Colab. Uso passlib con bcrypt para las contraseñas y python-jose para JWT. Los usuarios se guardan en un diccionario en memoria y el administrador admin/admin123 debe venir precargado.

Rol: Actúa como desarrolladora backend senior especializada en seguridad de APIs con FastAPI.

Especificación:
- POST /api/registro recibe usuario y password, guarda la contraseña hasheada con rol "user" y responde 201 sin devolver password ni hash.
- POST /api/token recibe usuario y password y devuelve un JWT con sub y rol (200). Si las credenciales son incorrectas responde 401.
- GET /api/perfil requiere Bearer token y responde 200 con usuario y rol para cualquier usuario autenticado. Sin token responde 401.
- GET /api/admin/panel solo permite rol admin. Un usuario normal recibe 403 y sin token 401.
- Usa inyección de dependencias (Depends) para obtener el usuario actual y para verificar el rol.

Output: Un único archivo app.py completo, listo para ejecutar, con comentarios breves.
```

## 4. Decisiones de diseño

- **¿Qué estructura elegiste y por qué?** Dejé todo en un solo `app.py` porque el reto es corto, pero separé las responsabilidades en funciones y dependencias: `hash_password` y `verificar_password` para las contraseñas, `crear_token_acceso` para emitir el JWT, `obtener_usuario_actual` para validar el token y `RequiereRol` para el control de acceso. Así cada paso se puede probar por separado y el RBAC se reutiliza con `Depends(RequiereRol("admin"))` en cualquier ruta.
- **¿Qué validaste en el borde de la API y qué dejaste a la lógica de negocio?** En el borde validé el formato de las entradas con modelos de Pydantic, la firma y la expiración del JWT, y que el usuario del token exista en la base. A la lógica de negocio dejé decidir qué rol puede entrar a cada ruta, que no se repitan usuarios (400 si ya existe) y que todo registro nuevo reciba el rol `user`, de modo que nadie pueda registrarse como admin.
- **Decisiones que no estaban en el contrato:** el token expira a los 30 minutos; los usuarios nuevos siempre son `user`; el registro responde con un `JSONResponse` que solo incluye `usuario` y `rol`, para que la contraseña y el hash nunca salgan; y un token de un usuario que ya no existe se rechaza con 401.
- **¿Qué cambiarías si mañana otro equipo consumiera tu API?** Movería `SECRET_KEY` a una variable de entorno, usaría una base de datos real (por ejemplo SQLAlchemy con SQLite o PostgreSQL) en lugar del diccionario en memoria, agregaría validación de longitud mínima de contraseña, límite de intentos de login (rate limiting) y documentaría los códigos de error en OpenAPI.

> Auditoría del código generado: antes de aceptarlo revisé línea por línea. Lo que corregiría o mejoraría está en la sección siguiente.

## 5. Errores, hallazgos y correcciones

- **¿Qué caso de la verificación falló primero?** Con la versión final del código, los 7 casos pasaron en la misma ejecución, así que ningún caso falló en la verificación. Los problemas que encontré fueron al auditar el código por mi cuenta.
- **Hallazgos de la auditoría:**
  1. El decorador de `/api/registro` tiene `status_code=210`, un código que no existe en el estándar HTTP. La prueba pasó porque la función devuelve un `JSONResponse` con `status_code=201`, que sobrescribe al del decorador. Debe ser `status_code=201`, y así también la documentación de Swagger mostraría el código correcto.
  2. `datetime.datetime.utcnow()` está obsoleto en Python 3.12 y posteriores. Lo correcto es `datetime.datetime.now(datetime.timezone.utc)`.
  3. `SECRET_KEY` está escrita directamente en el código. En un proyecto real debe leerse de una variable de entorno y no subirse al repositorio.
  4. El rol se toma del JWT y no se vuelve a consultar en la base. Si a un usuario le quitan el rol de admin, su token anterior sigue siendo válido hasta que expire.
  5. Existe un modelo `LoginUsuario` en JSON, pero `OAuth2PasswordBearer` espera un formulario en `tokenUrl`, por lo que el botón *Authorize* de Swagger no funciona con este endpoint.
- **¿Qué aprendiste al corregirlo?** Que pasar la verificación no significa que el código sea correcto: la prueba mide el comportamiento, pero no detecta un código de estado mal declarado ni una mala práctica como la clave secreta en el código. Por eso hay que auditar lo que genera la IA.
- **¿Qué harías distinto la próxima vez?** Pediría desde el prompt que el código evitara funciones obsoletas y que la configuración sensible viniera de variables de entorno, y revisaría los decoradores y los códigos de estado antes de ejecutar la verificación.

## 6. Evidencia

- **Commit:** [pega aquí el enlace de tu commit]
- **Cuaderno ejecutado:** [pega aquí el enlace al cuaderno en tu fork]
- **Presentación:** https://ijmarquezl.github.io/tecnm-desarrollo-web/presentaciones/sesion20.html

---
**Firma digital:** FernandaPalomo
