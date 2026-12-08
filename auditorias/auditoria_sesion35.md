# Bitácora de la Sesión 35 — Renderizado Dinámico del DOM y Estado del Cliente

**Materia:** Desarrollo de Aplicaciones Web (DAB-2201)  
**Docente Titular:** MCC. Iván Márquez Larios (`ijmarquezl`)  
**Estudiante:** Fernanda Palomo  
**Matrícula:** [23531112]  
**Track:** Python/FastAPI  
**Fecha:** 08/12/2026

---

## 1. Resultado al que llegué

**Resultado esperado:** Tu interfaz reactiva se verá así

Construí una lista reactiva de libros. El estado vive en un objeto de JavaScript (`estado.libros`) y la función `render()` reconstruye el `<ul id="lista">` cada vez que el estado cambia. Al pulsar **Eliminar**, el libro se quita del estado y la lista se vuelve a dibujar sin recargar la página.

```text
✅ Hay estado, render y eventos
✅ La página carga el renderizador
------------------------------------------------------------------------------
RESULTADO: 2/2 comprobaciones correctas. ¡Resultado logrado!
```

### Captura: antes de eliminar

![Lista antes de eliminar](capturas/sesion35_antes.png)

```html
<ul id="lista">
  <li data-id="1">Rayuela <button>Eliminar</button></li>
  <li data-id="2">Cien años de soledad <button>Eliminar</button></li>
</ul>
```

### Captura: después de eliminar el libro con id 1

![Lista después de eliminar](capturas/sesion35_despues.png)

```html
<ul id="lista">
  <li data-id="2">Cien años de soledad <button>Eliminar</button></li>
</ul>
```

## 2. Criterios de aceptación

- [x] Hay estado, render y eventos
- [x] La página carga el renderizador

## 3. Mi contrato C-R-E-O

| Elemento | Definición |
| :--- | :--- |
| **Contexto** | JavaScript nativo (ES6+) en el navegador, sin frameworks ni librerías. HTML5 con un `<ul id="lista">` que carga `app.js`. Los archivos se generan en Google Colab con `%%writefile`; la verificación es estática (revisa el código con expresiones regulares, no lo ejecuta). |
| **Rol** | Desarrollador(a) frontend que aplica el patrón *estado → render*: el estado es la única fuente de verdad y el DOM es una consecuencia de él. |
| **Especificación** | Entrada: un estado inicial con dos libros (`id`, `titulo`). Salida: un `<li data-id="…">` por libro, con su botón **Eliminar**. Regla: el clic en **Eliminar** modifica el estado (no el DOM) y llama a `render()`. Restricciones: sin recargar la página, sin peticiones HTTP (no aplican rutas ni códigos de estado en esta sesión), y el texto de los títulos se inserta como texto, no como HTML. |
| **Output** | Dos archivos completos: `index.html` (contenedor de la lista y `<script src="app.js">`) y `app.js` (estado, `render()`, `eliminarLibro()` y renderizado inicial), comentados en español. |

### Prompt que utilicé

```text
Actúa como desarrollador(a) frontend. Con JavaScript nativo, sin frameworks,
escribe app.js para una lista reactiva de libros:
- Un objeto `estado` con libros { id, titulo }: Rayuela (1) y Cien años de soledad (2).
- Una función render() que limpie y reconstruya <ul id="lista"> a partir del estado,
  con un <li data-id="..."> por libro y un botón "Eliminar".
- El botón debe quitar el libro del estado y volver a llamar a render(); nunca borrar
  el <li> directamente del DOM.
- Inserta los títulos con textContent, no con innerHTML.
- Ejecuta el primer render al cargar el documento.
Devuelve solo el código de app.js comentado en español.
```

## 4. Decisiones de diseño

- **¿Qué estructura elegiste y por qué?**  
  Separé la aplicación en cuatro partes: el estado, la función `render()`, la función `eliminarLibro(id)` que es la única que modifica el estado, y el renderizado inicial. Así el flujo siempre va en un solo sentido: *evento → cambia el estado → render → DOM*. Si en el futuro agrego “Agregar libro”, solo necesito otra función que cambie el estado y llame a `render()`.

- **¿Qué validaste en el borde y qué dejaste a la lógica?**  
  En esta sesión no hay API, así que el “borde” es la inserción en el DOM. Decidí construir los nodos con `createElement` y asignar el título con `textContent` en lugar de usar `innerHTML` con plantillas de texto. El contrato permitía cualquiera de las dos opciones, pero `textContent` evita que un título con etiquetas HTML se interprete como código, lo que conecta con lo visto sobre XSS en la sesión 19. La lógica de negocio (qué libro se elimina) se queda en `eliminarLibro`, que usa `filter` para crear un nuevo arreglo sin el libro en vez de mutar el original con `splice`.

  Otras decisiones que no estaban escritas en el contrato:
  - Usar `DOMContentLoaded` para hacer el primer render, de modo que el script funcione aunque se cargue en el `<head>`.
  - Agregar una guarda (`if (!listaUL) return;`) para que `render()` no falle si el contenedor no existe.
  - Comparar los `id` como números (`libro.id !== id`), porque el `id` viaja en el cierre de la función y no se lee del atributo `data-id`, que sería un texto.

- **¿Qué cambiarías si mañana otro equipo consumiera tu código?**  
  Cambiaría los listeners individuales por **delegación de eventos**: un solo `addEventListener` en el `<ul>` que lea el `data-id` del `<li>` pulsado. Hoy, cada render crea botones nuevos con su propio listener; funciona, pero con listas grandes es menos eficiente. También expondría funciones claras (`agregarLibro`, `eliminarLibro`) para que nadie modifique `estado` directamente.

## 5. Errores, hallazgos y correcciones

- **¿Qué caso de la verificación falló primero?**  
  Ninguno: la verificación pasó 2/2 en el primer intento. Sin embargo, ejecuté la celda de `index.html` dos veces y la sobrescribí; tuve que confirmar que la versión final seguía teniendo `id="lista"` y el `<script src="app.js">`.

- **¿Qué aprendiste al corregirlo?**  
  Que el verificador es **estático**: busca patrones en el texto (`estado`, `render`, `addEventListener`, `id="lista"`), pero no abre el navegador ni hace clic. Pasar en verde no prueba que la lista realmente se actualice; por eso abrí `index.html` en el navegador y comprobé a mano el antes y el después del clic (capturas de la sección 1). También entendí la pista conceptual: si hubiera borrado el `<li>` directamente con `remove()`, el siguiente `render()` lo habría hecho reaparecer, porque el libro seguiría en el estado.

- **¿Qué harías distinto la próxima vez?**  
  Probaría el comportamiento en el navegador antes de correr la verificación, y escribiría el contrato C-R-E-O antes de generar el código, no después, para que el prompt incluya desde el inicio restricciones como el uso de `textContent`.

## 6. Evidencia

- **Commit:** [enlace al commit]
- **Cuaderno ejecutado:** [enlace al cuaderno en tu fork]
- **Presentación:** https://ijmarquezl.github.io/tecnm-desarrollo-web/presentaciones/sesion35.html

---
**Firma digital:** FernandaPalomo
