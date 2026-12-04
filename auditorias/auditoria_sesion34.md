# Bitácora de la Sesión 34 — Integración Frontend: Fetch API y JavaScript Asíncrono

**Materia:** Desarrollo de Aplicaciones Web (DAB-2201)  
**Docente Titular:** MCC. Iván Márquez Larios (`ijmarquezl`)  
**Estudiante:** [Fernanda de jesus pat palomo]  
**Matrícula:** [2353112]  
**Track:** Python / FastAPI  
**Fecha:** [04/12/2026]  

---

## 1. Resultado al que llegué

**Resultado esperado:** Tu cliente se verá así en el navegador

En el cuaderno `sesion34_laboratorio.ipynb` se crearon los archivos `index.html` y `app.js`, y la celda de verificación (`revisar_archivo`) pasó todas las comprobaciones en verde:

- ✅ El cliente usa fetch, valida la respuesta y autentica
- ✅ La página carga el cliente
- `RESULTADO: 2/2 comprobaciones correctas. ¡Resultado logrado!`

*(Adjunta o describe aquí tu captura de la consola y la lista renderizada: `[Pega aquí la salida de la verificación / captura de consola y lista renderizada]`)*

---

## 2. Criterios de aceptación

- [x] El cliente usa fetch, valida la respuesta y autentica
- [x] La página carga el cliente

---

## 3. Mi contrato C-R-E-O

| Elemento | Definición |
| :--- | :--- |
| **Contexto** | Entorno de ejecución en Google Colab con Python 3.13 y frontend web con HTML5 y JavaScript asíncrono (`fetch` y `async/await`) consumiendo una API REST en `/api/libros` con autenticación mediante token `Bearer`. |
| **Rol** | Desarrollador frontend / full-stack enfocado en consumo asíncrono de APIs, validación explícita de respuestas HTTP y renderizado limpio del DOM. |
| **Especificación** | `index.html` con el contenedor `<ul id="lista"></ul>` y carga de `app.js`; `app.js` con funciones `async` usando `fetch`, validación de `respuesta.ok` antes de llamar a `respuesta.json()`, envío de encabezado `Authorization: Bearer ...`, uso de `JSON.stringify` al enviar cuerpos y renderizado de resultados en `#lista`. |
| **Output** | Archivos `index.html` y `app.js` funcionales que cumplen el contrato y pasan la verificación automática en verde. |

### Prompt que utilicé

> Pedí crear y verificar los archivos `index.html` y `app.js` para consumir `/api/libros` de forma asíncrona con `fetch` y `async/await`, validando `respuesta.ok` antes de parsear JSON, enviando `Authorization: Bearer` y `JSON.stringify` en envíos, y renderizando los elementos en `#lista`.

---

## 4. Decisiones de diseño

- **¿Qué estructura elegiste y por qué?**  
  Separé la estructura HTML (`index.html`, con `<ul id="lista"></ul>` y `<script src="app.js"></script>`) de la lógica en `app.js`, dividiendo el código en funciones pequeñas y enfocadas: `obtenerToken()`, `cargarLibros()`, `crearLibro()` y `renderizarLista(libros)`. Así cada responsabilidad queda clara y es fácil de mantener o depurar.
- **¿Qué validaste en el borde de la API y qué dejaste a la lógica de negocio?**  
  En el borde del cliente (al recibir la respuesta de `fetch`) se valida `respuesta.ok` antes de parsear el JSON y lanzar un error con el código HTTP si la petición falla, además de verificar que exista el elemento `#lista` en el DOM y normalizar si la respuesta viene como arreglo o dentro de `datos.libros`. Las reglas del dominio, persistencia y validación de datos del lado del servidor quedan en la API backend.
- **¿Qué cambiarías si mañana otro equipo consumiera tu API?**  
  Definiría un manejo centralizado de errores HTTP (por ejemplo, para `401`/`403` o mensajes estructurados de error del backend), configuraría la URL base de la API de forma parametrizada según el entorno y documentaría el esquema exacto de respuesta y autenticación.

---

## 5. Errores, hallazgos y correcciones

- **¿Qué caso de la verificación falló primero?**  
  La verificación pasó `2/2` comprobaciones en verde al validar los patrones requeridos en `app.js` y `index.html`. Aun así, en pruebas de integración frontend lo más habitual de cuidar es que `fetch` no rechaza automáticamente respuestas HTTP `404` o `500` si no se revisa `respuesta.ok`, o que el DOM aún no esté listo al buscar `#lista`.
- **¿Qué aprendiste al corregirlo?**  
  Que comprobar `if (!respuesta.ok)` antes de `await respuesta.json()` evita intentar interpretar respuestas de error como datos válidos y hace explícito el fallo HTTP, mientras que escuchar `DOMContentLoaded` asegura que `#lista` ya exista al renderizar.
- **¿Qué harías distinto la próxima vez?**  
  Probar desde el inicio tanto respuestas exitosas (`200`/`201`) como respuestas de error (`401`/`404`) y agregar un estado visual claro de carga y error en la interfaz.

---

## 6. Evidencia

- **Commit:** [enlace al commit]
- **Cuaderno ejecutado:** [enlace al cuaderno en tu fork]
- **Presentación:** https://ijmarquezl.github.io/tecnm-desarrollo-web/presentaciones/sesion34.html

**Firma digital:** [FernandaPalomo]
