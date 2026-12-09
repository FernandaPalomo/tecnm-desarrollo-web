# Bitácora de la Sesión 38 — Tareas en Segundo Plano (Background Tasks) Asíncronas

**Materia:** Desarrollo de Aplicaciones Web (DAB-2201)  
**Docente Titular:** MCC. Iván Márquez Larios (`ijmarquezl`)  
**Estudiante:** Fernanda de Jesús Pat Palomo  
**Matrícula:** 23531112  
**Track:** Python/FastAPI  
**Fecha:** 09/12/2026

---

## 1. Resultado al que llegué

**Resultado esperado:** Tu tarea en segundo plano se verá así

Implementé en `app.py` un reporte que se procesa en segundo plano con `BackgroundTasks`. `POST /api/reportes` responde 202 con `tarea_id` y `estado: en_proceso`, y el trabajo escribe el email en `reportes.log`. `GET /api/reportes/{tarea_id}` responde 200 con `estado: completado`, y una tarea inexistente responde 404. La verificación terminó en verde:

```text
==============================================================================
VERIFICACIÓN DEL RESULTADO · 3 casos · app.py
==============================================================================
✅ 01. El reporte se acepta de inmediato
✅ 02. La tarea se consulta por id
✅ 03. Una tarea inexistente es 404
------------------------------------------------------------------------------
RESULTADO: 3/3 casos correctos. ¡Resultado logrado!

✅ El trabajo quedó registrado en el log
RESULTADO: 1/1 comprobaciones correctas. ¡Resultado logrado!

✅ Se usa BackgroundTasks
RESULTADO: 1/1 comprobaciones correctas. ¡Resultado logrado!
```

**Contenido de `reportes.log`:**

```text
ana@ejemplo.com
```

**Tiempo de respuesta del POST:** [pega aquí el tiempo medido, por ejemplo en ms]

## 2. Criterios de aceptación

- [x] El reporte se acepta de inmediato → HTTP 202
- [x] La tarea se consulta por id → HTTP 200
- [x] Una tarea inexistente es 404 → HTTP 404
- [x] El trabajo quedó registrado en el log
- [x] Se usa BackgroundTasks

## 3. Mi contrato C-R-E-O

| Elemento | Definición |
| :--- | :--- |
| **Contexto** | Python/FastAPI en Google Colab. Almacenamiento en memoria (diccionario) para el estado de las tareas y un archivo `reportes.log` como efecto secundario. Se necesitó instalar `email-validator` para validar correos con `EmailStr`. |
| **Rol** | Desarrollador backend que diseña endpoints que responden rápido y delegan el trabajo lento a tareas en segundo plano. |
| **Especificación** | `POST /api/reportes` recibe `{"email": ...}` y responde 202 con `tarea_id` y `estado: en_proceso`; agrega el trabajo con `BackgroundTasks`, que escribe el email en `reportes.log`. `GET /api/reportes/{tarea_id}` responde 200 con `estado: completado`, o 404 si el id no existe. |
| **Output** | Un solo archivo `app.py` con la aplicación FastAPI completa. |

### Prompt que utilicé

```text
Contexto: Trabajo con Python/FastAPI y necesito responder rápido cuando una tarea es lenta.
Rol: Actúa como desarrollador backend experto en FastAPI.
Especificación: Crea POST /api/reportes que reciba {"email": ...}, responda 202 con tarea_id y estado "en_proceso", y use BackgroundTasks para escribir el email en reportes.log. Crea GET /api/reportes/{tarea_id} que responda 200 con estado "completado" y 404 si la tarea no existe. Valida el email.
Output: Entrégame un único archivo app.py listo para ejecutar con uvicorn.
```

## 4. Decisiones de diseño

- **¿Qué estructura elegiste y por qué?** Separé el trabajo en una función `procesar_reporte_bg` que se registra con `background_tasks.add_task`, de modo que el endpoint solo crea la tarea, guarda su estado `en_proceso` y responde 202 sin hacer el trabajo pesado antes. Guardé el estado en un diccionario en memoria porque es lo más simple para este ejercicio, y generé el identificador con `uuid4` para que sea único.
- **¿Qué validaste en el borde de la API y qué dejaste a la lógica de negocio?** En el borde validé que el cuerpo tenga un `email` con formato correcto usando `EmailStr` de Pydantic, y que el `tarea_id` exista (si no, 404). La escritura del log y el cambio de estado a `completado` quedan en la tarea en segundo plano.
- **¿Qué cambiarías si mañana otro equipo consumiera tu API?** Reemplazaría el diccionario en memoria por una base de datos o Redis, porque el estado se pierde al reiniciar el servidor y no se comparte entre varios procesos. También usaría una cola real (como Celery o RQ) para trabajos pesados o que necesiten reintentos, agregaría el estado `error` por si la tarea falla, y documentaría los códigos de respuesta.

> Decisión que no estaba en el contrato: usé `uuid4` para el `tarea_id` y abrí el log en modo `"a"` (agregar) para no borrar los registros anteriores.

## 5. Errores, hallazgos y correcciones

- **¿Qué caso de la verificación falló primero?** Ninguno: los tres casos HTTP, la revisión del log y la de `BackgroundTasks` pasaron en la primera ejecución.
- **¿Qué aprendiste al corregirlo?** Aprendí que `EmailStr` necesita el paquete `email-validator`, por eso lo instalé aparte. También aprendí que `BackgroundTasks` se ejecuta después de enviar la respuesta, y que el cliente recibe el 202 sin esperar el trabajo; el log demuestra que sí se ejecutó.
- **¿Qué harías distinto la próxima vez?** Mediría el tiempo de respuesta del POST para comprobar con números que responde antes de terminar el trabajo (por ejemplo, agregando una pausa simulada en la tarea). Además manejaría errores en la tarea en segundo plano para que el estado no quede en `en_proceso` si algo falla.

## 6. Evidencia

- **Commit:** [enlace al commit]
- **Cuaderno ejecutado:** [enlace al cuaderno en tu fork]
- **Presentación:** https://ijmarquezl.github.io/tecnm-desarrollo-web/presentaciones/sesion38.html

---
**Firma digital:** FernandaPalomo
