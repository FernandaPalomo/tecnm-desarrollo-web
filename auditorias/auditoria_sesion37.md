# Bitácora de la Sesión 37 — Pruebas Automatizadas E2E con Postman / Newman CLI

**Materia:** Desarrollo de Aplicaciones Web (DAB-2201)  
**Docente Titular:** MCC. Iván Márquez Larios (`ijmarquezl`)  
**Estudiante:** Fernanda de Jesús Pat Palomo  
**Matrícula:** 23531112  
**Track:** Python/FastAPI  
**Fecha:** 09/12/2026

---

## 1. Resultado al que llegué

**Resultado esperado:** Tu suite E2E se verá así

Construí la colección `coleccion.json` (esquema Postman v2.1) y el entorno `entorno.json`. La colección recorre en orden registro, login, crear libro, listar libros y perfil; el login guarda el token con `pm.environment.set` y las peticiones protegidas lo usan con `{{token}}`. La celda de verificación terminó con todos los casos en verde:

```text
✅ La colección tiene aserciones y variables
✅ El entorno define la URL base
✅ La colección tiene al menos cinco peticiones
------------------------------------------------------------------------------
RESULTADO: 3/3 comprobaciones correctas. ¡Resultado logrado!
```

## 2. Criterios de aceptación

- [x] La colección tiene aserciones y variables
- [x] El entorno define la URL base
- [x] La colección tiene al menos cinco peticiones

## 3. Mi contrato C-R-E-O

| Elemento | Definición |
| :--- | :--- |
| **Contexto** | Desarrollo web con Python/FastAPI, ejecutado en Google Colab. Pruebas E2E con Postman (colección v2.1) y Newman CLI contra una API local en `http://127.0.0.1:8000`. |
| **Rol** | Ingeniero de QA / automatización de pruebas que diseña suites E2E para APIs REST con autenticación JWT. |
| **Especificación** | Cinco peticiones en orden: `POST /registro` (201), `POST /login` (200, guarda `access_token` en la variable `token`), `POST /libros` (201, con `Authorization: Bearer {{token}}`), `GET /libros` (200) y `GET /perfil` (200, con Bearer). Cada petición lleva una aserción sobre el código HTTP. La URL base va en la variable `{{base_url}}` del entorno. |
| **Output** | Dos archivos JSON válidos: `coleccion.json` (colección Postman v2.1) y `entorno.json` (variables `base_url` y `token`). |

### Prompt que utilicé

```text
Contexto: Estoy trabajando en Python/FastAPI y quiero automatizar pruebas E2E con Postman y Newman CLI.
Rol: Actúa como ingeniero de QA especializado en pruebas automatizadas de APIs REST.
Especificación: Crea una colección Postman con esquema v2.1 y al menos cinco peticiones en orden: registro (POST, 201), login (POST, 200, guarda el token con pm.environment.set), crear libro (POST, 201, con Authorization Bearer {{token}}), listar libros (GET, 200) y perfil (GET, 200, con Bearer {{token}}). Cada petición debe incluir una aserción con pm.test sobre el código HTTP y, cuando sea posible, sobre el JSON. Usa la variable {{base_url}} para la URL.
Output: Entrégame dos archivos JSON: coleccion.json y entorno.json, listos para ejecutar con "newman run coleccion.json -e entorno.json".
```

## 4. Decisiones de diseño

- **¿Qué estructura elegiste y por qué?** Puse las peticiones en el orden del flujo real del usuario (registro, login, crear, listar, perfil), porque en Postman el orden de los elementos es el orden de ejecución y cada paso depende del anterior. Usé `{{base_url}}` en todas las URL para cambiar de servidor sin tocar la colección, y dejé `token` vacío en el entorno para que el login lo llene en tiempo de ejecución.
- **¿Qué validaste en el borde de la API y qué dejaste a la lógica de negocio?** En las pruebas validé el código HTTP de cada respuesta (201 y 200) y la presencia del token tras el login. La validación de datos (formato de correo, unicidad del usuario, contraseña) corresponde a la lógica de la API, no a la suite; la suite solo comprueba que el flujo completo responde como se espera.
- **¿Qué cambiarías si mañana otro equipo consumiera tu API?** Agregaría aserciones sobre el contenido del JSON (por ejemplo, que el libro creado aparezca en el listado y que `/perfil` devuelva el usuario registrado), generaría datos únicos por ejecución (para que el registro no falle por usuario repetido) y documentaría la colección y el entorno en el repositorio para que puedan correrla con Newman sin ayuda.

> Una decisión que no estaba en el contrato: usé el campo `access_token` del JSON de login como fuente del token y envié el encabezado `Authorization: Bearer {{token}}` solo en las rutas protegidas (crear libro y perfil).

## 5. Errores, hallazgos y correcciones

- **¿Qué caso de la verificación falló primero?** Ninguno: los tres casos pasaron en la primera ejecución.
- **¿Qué aprendiste al corregirlo?** Aprendí que la verificación solo revisa la estructura de los archivos (aserciones, variables, número de peticiones), no que la API responda. Que el cuaderno esté en verde no demuestra que el flujo funcione de punta a punta; para eso hay que correr Newman contra el servidor levantado.
- **¿Qué harías distinto la próxima vez?** Levantaría la API de FastAPI y ejecutaría `newman run coleccion.json -e entorno.json` para anexar la salida real, validaría también el contenido del JSON en cada petición, y usaría datos únicos en el registro para poder repetir la suite sin errores.

## 6. Evidencia

- **Commit:** [enlace al commit]
- **Cuaderno ejecutado:** [enlace al cuaderno en tu fork]
- **Presentación:** https://ijmarquezl.github.io/tecnm-desarrollo-web/presentaciones/sesion37.html

---
**Firma digital:** FernandaPalomo
