# Bitácora de la Sesión 36 — Arquitectura Single Page Application (SPA) Ligera

**Materia:** Desarrollo de Aplicaciones Web (DAB-2201)  
**Docente Titular:** MCC. Iván Márquez Larios (`ijmarquezl`)  
**Estudiante:** Fernanda Palomo  
**Matrícula:** 23531112  
**Track:** Python/FastAPI  
**Fecha:** 08/12/2026

---

## 1. Resultado al que llegué

**Resultado esperado:** Tu SPA se verá así

Construí una SPA ligera con un ruteador por hash. `index.html` tiene un único contenedor `<div id="app">` y un enlace `href="#/libros"`; `router.js` lee `location.hash`, elige la vista y la pinta dentro de `#app` sin recargar el documento.

```text
✅ El ruteador escucha el hash y renderiza vistas
✅ La página contiene el contenedor y los enlaces
------------------------------------------------------------------------------
RESULTADO: 2/2 comprobaciones correctas. ¡Resultado logrado!
```

### Captura 1: `http://localhost:8000/#/libros` → lista de libros

![Vista de lista](capturas/sesion36_lista.png)

### Captura 2: `http://localhost:8000/#/libros/1` → detalle del libro 1

![Vista de detalle](capturas/sesion36_detalle.png)

### Captura 3: `http://localhost:8000/#/no-existe` → vista 404

![Vista 404](capturas/sesion36_404.png)

> Las capturas se tomaron sirviendo la carpeta con `python -m http.server 8000` y cambiando el hash en la barra de direcciones. En la pestaña *Red* de las herramientas del navegador no aparece una nueva petición del documento al navegar: solo cambia el contenido de `#app`.

## 2. Criterios de aceptación

- [x] El ruteador escucha el hash y renderiza vistas
- [x] La página contiene el contenedor y los enlaces

## 3. Mi contrato C-R-E-O

| Elemento | Definición |
| :--- | :--- |
| **Contexto** | JavaScript nativo (ES6+) en el navegador, sin frameworks ni librerías de ruteo. HTML5 con un solo documento que carga `router.js`. Archivos generados en Google Colab con `%%writefile` y servidos localmente en el puerto 8000. Los datos son una lista simulada de libros; no hay backend en esta sesión. |
| **Rol** | Desarrollador(a) frontend que implementa un ruteador del lado del cliente: una función que lee el hash, decide qué vista corresponde y la renderiza. |
| **Especificación** | Rutas: `#/libros` → lista de libros con enlaces al detalle; `#/libros/{id}` → detalle (título y autor) del libro con ese `id` numérico; cualquier otra ruta → vista 404. Un `id` que no existe también muestra 404 (“Libro no encontrado”). Sin hash, se muestra la lista. El ruteador escucha `hashchange` y `DOMContentLoaded`. Como el hash no viaja al servidor, no hay códigos HTTP reales: el 404 es una vista, el servidor siempre responde 200 con `index.html`. |
| **Output** | Dos archivos completos: `index.html` (contenedor `#app`, enlace `href="#/libros"` y `<script src="router.js">`) y `router.js` (datos, función `render()` y listeners), comentados en español. |

### Prompt que utilicé

```text
Actúa como desarrollador(a) frontend. Con JavaScript nativo, sin frameworks,
escribe router.js para una SPA de libros con ruteo por hash:
- Una lista simulada de 3 libros { id, titulo, autor }.
- Una función render() que lea location.hash y pinte la vista dentro de #app:
  #/libros → lista con enlaces a #/libros/{id};
  #/libros/{id} → detalle con título, autor y enlace para volver;
  id inexistente o ruta desconocida → vista 404.
- Si no hay hash, mostrar la lista.
- Escuchar los eventos hashchange y DOMContentLoaded.
- Obtener los datos con fetch().
Devuelve solo el código de router.js comentado en español.
```

## 4. Decisiones de diseño

- **¿Qué estructura elegiste y por qué?**  
  Una sola función `render()` que actúa como ruteador: lee el hash y evalúa las rutas en orden, de la más específica a la por defecto (`#/libros`, luego `#/libros/{id}` con una expresión regular, y al final el 404). Cada rama termina con `return`, así que solo se pinta una vista. La misma función se conecta a `hashchange` (navegación) y a `DOMContentLoaded` (primera carga o recarga directa de una URL como `#/libros/1`).

- **¿Qué validaste en el borde y qué dejaste a la lógica?**  
  El “borde” de esta SPA es la URL. La expresión regular `^#\/libros\/(\d+)$` valida que el `id` sea numérico antes de buscarlo; algo como `#/libros/abc` no coincide y cae en el 404 general. Después, la lógica busca el libro en los datos y, si no existe, muestra un 404 específico (“Libro no encontrado”), distinto del 404 de ruta desconocida.

  Decisiones que no estaban escritas en el contrato:
  - **Ruta por defecto:** si el hash está vacío, uso `#/libros` en lugar de mostrar el 404, para que la página de inicio sea la lista.
  - **Dos tipos de 404:** ruta inexistente frente a libro inexistente.
  - **Datos mediante `fetch()`:** cargo la lista con `fetch` desde una URL `data:` para que el ruteador ya tenga la forma asíncrona (`async/await`) que tendrá cuando los libros vengan de una API real.

- **¿Qué cambiarías si mañana otro equipo consumiera tu código?**  
  Cambiaría el `fetch` a la URL `data:` por un `fetch("/api/libros")` real, servido por FastAPI. Separaría el ruteador en una tabla de rutas (patrón → función de vista) para que agregar una vista no implique otro `if`. Además, construiría las vistas con `textContent` en lugar de `innerHTML` con plantillas: hoy los títulos son datos fijos, pero cuando vengan de una API un título con HTML se interpretaría como código (el riesgo de XSS de la sesión 19). También usaría `parseInt(valor, 10)` para que la conversión del `id` sea explícita.

## 5. Errores, hallazgos y correcciones

- **¿Qué caso de la verificación falló primero?**  
  El criterio “El ruteador escucha el hash y renderiza vistas” exige que `router.js` contenga `fetch(`, aunque el contrato del reto no menciona obtener datos. No lo había previsto, porque mis libros estaban en un arreglo local. Lo resolví cargando el arreglo con `fetch` sobre una URL `data:` y agregando `async/await` a `render()`.

- **¿Qué aprendiste al corregirlo?**  
  Que el verificador revisa el texto del código con expresiones regulares, pero no lo ejecuta: no abre el navegador ni cambia el hash. Por eso pasar en verde no demuestra que las tres rutas funcionen; las comprobé a mano en el navegador (capturas de la sección 1). También reconozco que mi `fetch` a una URL `data:` cumple con la verificación, pero es un recurso provisional: tiene sentido solo como preparación para consumir una API real. Además, entendí por qué el hash es ideal para una SPA sin configurar el servidor: el navegador no lo envía en la petición, así que `#/libros/1` y `#/no-existe` siempre cargan el mismo `index.html` y el ruteador decide.

- **¿Qué harías distinto la próxima vez?**  
  Leería primero la celda de verificación junto con el contrato para detectar requisitos implícitos como `fetch(`, y conectaría el ruteador a un endpoint real de FastAPI desde el inicio en lugar de simular la petición.

## 6. Evidencia

- **Commit:** [enlace al commit]
- **Cuaderno ejecutado:** [enlace al cuaderno en tu fork]
- **Presentación:** https://ijmarquezl.github.io/tecnm-desarrollo-web/presentaciones/sesion36.html

---
**Firma digital:** FernandaPalomo
