# Bitácora de la Sesión 31 — Contenedorización Básica con Docker y Dockerfiles

**Materia:** Desarrollo de Aplicaciones Web (DAB-2201)  
**Docente Titular:** MCC. Iván Márquez Larios (`ijmarquezl`)  
**Estudiante:** Fernanda Palomo  
**Matrícula:** 23531112  
**Track:** Python/FastAPI  
**Fecha:** 01/12/2026

---

## 1. Resultado al que llegué

**Resultado esperado:** Tu imagen se construirá y ejecutará así

```text
✅ Dockerfile reproducible y sin secretos
✅ Usuario sin privilegios y arranque con uvicorn
✅ Contexto de construcción limpio
✅ Dependencias declaradas
------------------------------------------------------------------------------
RESULTADO: 4/4 comprobaciones correctas. ¡Resultado logrado!
```

## 2. Criterios de aceptación

- [x] Dockerfile reproducible y sin secretos
- [x] Usuario sin privilegios y arranque con uvicorn
- [x] Contexto de construcción limpio
- [x] Dependencias declaradas

## 3. Mi contrato C-R-E-O

| Elemento | Definición |
| :--- | :--- |
| **Contexto** | Docker con imagen `python:3.12-slim`, API FastAPI servida con uvicorn en el puerto 8000; archivos escritos desde Colab |
| **Rol** | Ingeniero DevOps especialista en imágenes Docker pequeñas y seguras |
| **Especificación** | Base con versión fija slim; `WORKDIR /app`; `COPY requirements.txt` + `pip install` antes de `COPY . .`; usuario `appuser` creado con `adduser` y `USER appuser`; `EXPOSE 8000` y `CMD` con uvicorn; `.dockerignore` con `.git`, `__pycache__` y `.env`; sin `COPY .env` ni secretos en `ENV` |
| **Output** | `Dockerfile`, `.dockerignore` y `requirements.txt` con versiones fijas |

### Prompt que utilicé

```text
CONTEXTO: API FastAPI (archivo app.py, objeto app) que se va a contenedorizar con Docker. Debe servirse con uvicorn en el puerto 8000.

ROL: Actúa como ingeniero DevOps especialista en imágenes Docker pequeñas y seguras.

ESPECIFICACIÓN:
1. FROM python:3.12-slim (versión fija).
2. WORKDIR /app.
3. Copiar requirements.txt e instalar con pip --no-cache-dir ANTES de copiar el código, para aprovechar la caché de capas.
4. Crear un usuario sin privilegios appuser (adduser) y ejecutar con USER appuser.
5. EXPOSE 8000 y CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"].
6. No copiar .env ni definir secretos con ENV.
7. .dockerignore que excluya .git, __pycache__, .env, entornos virtuales y bases .db.
8. requirements.txt con versiones fijas de fastapi y uvicorn.

OUTPUT: Solo los tres archivos, con un comentario por instrucción del Dockerfile.
```

## 4. Decisiones de diseño

- **Orden de capas:** `requirements.txt` → `pip install` → `COPY . .`. Si solo cambia el código, Docker reutiliza la capa de dependencias y la reconstrucción es mucho más rápida.
- **Decisiones fuera del contrato:** fijé versiones en `requirements.txt` (`fastapi==0.115.6`, `uvicorn[standard]==0.32.1`), porque sin versión la imagen de hoy y la de dentro de un mes podrían ser distintas. Agregué `PYTHONDONTWRITEBYTECODE`/`PYTHONUNBUFFERED` y `chown` de `/app` para que `appuser` pueda leer el código.
- **`.dockerignore`:** además de `.git`, `__pycache__` y `.env`, excluí `.venv`, `*.db` y los cuadernos; la base de datos no debe viajar dentro de la imagen. Dejé `!.env.example` para que la plantilla sí se pueda incluir.
- **Si otro equipo lo usara:** los secretos llegarían al contenedor con `docker run --env-file .env` o con las variables del servicio en la nube, nunca dentro de la imagen.

## 5. Errores, hallazgos y correcciones

- **Lo que no se pudo probar:** Colab no tiene Docker, así que la imagen **no se construyó**; el verificador solo revisa el texto de los tres archivos. Sí comprobé que las versiones fijas existen en PyPI (`pip download fastapi==0.115.6 uvicorn==0.32.1` las descargó sin error).
- **Cuidado detectado:** el verificador prohíbe literalmente `USER root`, pero no impediría un Dockerfile que simplemente no tenga `USER` (que también corre como root). Por eso revisé a mano que `USER appuser` vaya **después** de instalar dependencias y **antes** del `CMD`.
- **La próxima vez:** construiría la imagen en Codespaces (que sí tiene Docker) con `docker build -t libros-api .` y revisaría con `docker run --rm libros-api whoami` que el proceso no sea root.

## 6. Evidencia

- **Commit:** (se agrega al hacer el commit)
- **Cuaderno ejecutado:** https://github.com/FernandaPalomo/tecnm-desarrollo-web/blob/main/laboratorios/sesion31/sesion31_laboratorio.ipynb
- **Presentación:** https://ijmarquezl.github.io/tecnm-desarrollo-web/presentaciones/sesion31.html

---
**Firma digital:** FernandaPalomo
