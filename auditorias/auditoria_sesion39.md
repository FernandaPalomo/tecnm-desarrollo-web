# Bitácora de la Sesión 39 — Monitoreo, Métricas de Salud (/health) y Profiling Web

**Materia:** Desarrollo de Aplicaciones Web (DAB-2201)  
**Docente Titular:** MCC. Iván Márquez Larios (`ijmarquezl`)  
**Estudiante:** Fernanda Palomo  
**Matrícula:** 23531112  
**Track:** Python/FastAPI  
**Fecha:** 10/12/2026

---

## 1. Resultado al que llegué

**Resultado esperado:** Tu healthcheck se verá así

```text
==============================================================================
VERIFICACIÓN DEL RESULTADO · 3 casos · app.py
==============================================================================
✅ 01. El servicio sano responde 200
✅ 02. El fallo simulado responde 503
✅ 03. Las métricas están disponibles
------------------------------------------------------------------------------
RESULTADO: 3/3 casos correctos. ¡Resultado logrado!
```

Respuestas obtenidas:

```text
GET /health                      → 200 {"status":"ok","db":"ok","version":"1.0.0"}
GET /health?simular_fallo=true   → 503 {"status":"error","db":"error","version":"1.0.0"}
GET /api/metricas                → 200 {"uptime":<segundos>,"version":"1.0.0"}
```

## 2. Criterios de aceptación

- [x] El servicio sano responde 200 → HTTP 200
- [x] El fallo simulado responde 503 → HTTP 503
- [x] Las métricas están disponibles → HTTP 200

## 3. Mi contrato C-R-E-O

| Elemento | Definición |
| :--- | :--- |
| **Contexto** | FastAPI sobre Python 3.13 en Google Colab, verificado con `verificar.py` del repositorio del curso. Sin dependencias externas de infraestructura; un solo archivo `app.py`. |
| **Rol** | Desarrollador backend responsable de observabilidad (healthchecks y métricas para un balanceador de carga). |
| **Especificación** | `GET /health` → 200 con `status: ok`, `db: ok` y `version`. `GET /health?simular_fallo=true` → 503 con `status: error` y `db: error`. `GET /api/metricas` → 200 con `uptime` (segundos desde el arranque) y `version`. El healthcheck debe consultar la base de datos con una operación barata (`SELECT 1`) y la respuesta no debe exponer secretos, rutas internas ni trazas de error. |
| **Output** | Un único archivo `app.py` listo para `%%writefile`, sin explicaciones adicionales. |

### Prompt que utilicé

```text
Actúa como desarrollador backend de FastAPI. Escribe un app.py que exponga
GET /health (200 con status, db y version; 503 si se pasa simular_fallo=true)
y GET /api/metricas (200 con uptime en segundos y version "1.0.0").
El healthcheck debe ser barato y no exponer secretos ni rutas internas.
Devuelve solo el código.
```

## 4. Decisiones de diseño

- **Estructura:** un solo archivo con dos endpoints y constantes globales (`VERSION`, `start_time`). Es suficiente para el alcance de la sesión y facilita que el verificador lo levante sin configuración.
- **Uptime dinámico:** guardé `start_time` al importar el módulo y calculo `time.time() - start_time` en cada petición, en lugar de un valor fijo como el del ejemplo.
- **Código de estado con `Response`:** en vez de lanzar `HTTPException` (que envolvería el cuerpo en `{"detail": ...}`), modifiqué `response.status_code` a 503 para conservar exactamente la forma del JSON del contrato.
- **Validación en el borde:** FastAPI convierte `simular_fallo` a `bool` automáticamente; un valor inválido devuelve 422 sin llegar a la lógica.
- **Si otro equipo consumiera la API:** separaría `/health/live` (el proceso responde) de `/health/ready` (la base responde), documentaría el contrato en OpenAPI y redondearía `uptime` a un decimal para que sea más legible.

## 5. Errores, hallazgos y correcciones

- **Primer caso que falló:** ninguno; los tres casos pasaron en la primera ejecución.
- **Hallazgo importante:** la verificación quedó en verde, pero mi versión **no consulta realmente la base de datos**: el `db: ok` está fijo en el código. El contrato pide que el healthcheck consulte la base y no solo el proceso, y el verificador no puede detectarlo porque solo compara códigos y JSON. Aprendí que "verde" no significa "cumple todo el contrato".
- **Corrección propuesta:** sustituir la simulación por una consulta mínima, por ejemplo:

```python
import sqlite3

def db_ok() -> bool:
    try:
        with sqlite3.connect("app.db", timeout=1) as conn:
            conn.execute("SELECT 1")
        return True
    except Exception:
        return False
```

  y responder 503 cuando `simular_fallo` sea verdadero **o** `db_ok()` devuelva `False`, sin incluir el mensaje de la excepción en la respuesta.
- **Qué haría distinto:** leer los requisitos que el verificador no prueba (consulta real a la base, no exponer secretos) y revisarlos a mano antes de dar la sesión por terminada.

## 6. Evidencia

- **Capturas:** [agregar captura de la respuesta 200 de `/health`] · [agregar captura de la respuesta 503 de `/health?simular_fallo=true`]
- **Commit:** [enlace al commit]
- **Cuaderno ejecutado:** [enlace al cuaderno en tu fork]
- **Presentación:** https://ijmarquezl.github.io/tecnm-desarrollo-web/presentaciones/sesion39.html

---
**Firma digital:** FernandaPalomo
