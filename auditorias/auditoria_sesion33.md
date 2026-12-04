# Bitácora de la Sesión 33 — Servidores ASGI / WSGI en Producción (Uvicorn / Nginx)

**Materia:** Desarrollo de Aplicaciones Web (DAB-2201)  
**Docente Titular:** MCC. Iván Márquez Larios (`ijmarquezl`)  
**Estudiante:** [Fernanda De Jesus Pat Palomo]  
**Matrícula:** [23531112]  
**Track:** Python / FastAPI  
**Fecha:** [DD/MM/AAAA]  

---

## 1. Resultado al que llegué

**Resultado esperado:** Tu configuración de producción se verá así

En el cuaderno `sesion33_laboratorio.ipynb` se generaron `gunicorn_conf.py`, `nginx.conf` y `start.sh`, y ambas celdas de verificación pasaron en verde:

- Primera verificación (`revisar_archivo`):
  - ✅ Gunicorn usa la fórmula de workers
  - ✅ Nginx hace proxy y limita el cuerpo
  - ✅ Arranque de producción sin reload
  - `RESULTADO: 3/3 comprobaciones correctas. ¡Resultado logrado!`
- Segunda verificación (`revisar_python`):
  - ✅ La fórmula de workers es la esperada
  - `RESULTADO: 1/1 comprobaciones correctas. ¡Resultado logrado!`

---

## 2. Criterios de aceptación

- [x] Gunicorn usa la fórmula de workers
- [x] Nginx hace proxy y limita el cuerpo
- [x] Arranque de producción sin reload
- [x] La fórmula de workers es la esperada

---

## 3. Mi contrato C-R-E-O

| Elemento | Definición |
| :--- | :--- |
| **Contexto** | Entorno de ejecución en Google Colab con Python 3.13 y FastAPI/Uvicorn/Gunicorn, preparando archivos de despliegue en producción (`gunicorn_conf.py`, `nginx.conf` y `start.sh`) sin usar `--reload`. |
| **Rol** | Ingeniero backend / DevOps enfocado en configuración segura y estable de servidores ASGI/WSGI y proxy inverso para producción. |
| **Especificación** | `gunicorn_conf.py` con `workers = 2 * multiprocessing.cpu_count() + 1` y `UvicornWorker`; `nginx.conf` escuchando en el puerto `80`, haciendo `proxy_pass` a `http://127.0.0.1:8000`, con `gzip on` y `client_max_body_size`; `start.sh` arrancando con `gunicorn` sin `--reload`. |
| **Output** | Archivos `gunicorn_conf.py`, `nginx.conf` y `start.sh` válidos y listos para pasar las verificaciones del cuaderno. |

### Prompt que utilicé

> Pedí generar y verificar los archivos de producción para Gunicorn (`gunicorn_conf.py`), Nginx (`nginx.conf`) y el script de arranque (`start.sh`) sin `--reload`, asegurando que pasen las comprobaciones de archivos y de fórmula de workers en el cuaderno de la Sesión 33.

---

## 4. Decisiones de diseño

- **¿Qué estructura elegiste y por qué?**  
  Separé la configuración en tres archivos con responsabilidades claras: `gunicorn_conf.py` para el proceso de aplicación y workers asíncronos (`UvicornWorker`), `nginx.conf` para el proxy inverso en el puerto `80`, compresión `gzip` y límite de tamaño de cuerpo (`client_max_body_size 10m`), y `start.sh` con `set -e` y `exec gunicorn` para un arranque limpio en producción.
- **¿Qué validaste en el borde de la API y qué dejaste a la lógica de negocio?**  
  En el borde (Nginx) se delimita el tamaño máximo del cuerpo entrante (`client_max_body_size`), se habilita `gzip` y se reenvían cabeceras de proxy (`Host`, `X-Real-IP`, `X-Forwarded-For`, `X-Forwarded-Proto`) hacia `127.0.0.1:8000`. La lógica de aplicación, validación de datos y reglas del dominio permanecen en la app FastAPI ejecutada por los workers de Gunicorn/Uvicorn.
- **¿Qué cambiarías si mañana otro equipo consumiera tu API?**  
  Ajustaría `timeout` y el número de workers según mediciones reales de carga y memoria del contenedor, definiría orígenes/dominios explícitos en lugar de comodines y documentaría variables de entorno y puertos esperados en el despliegue.

---

## 5. Errores, hallazgos y correcciones

- **¿Qué caso de la verificación falló primero?**  
  Primero falló la comprobación de Nginx porque `proxy_pass` apuntaba a un nombre de `upstream` (`app_backend`) en lugar de una URL con `http://127.0.0.1:...` como esperaba el patrón de verificación; después, al reescribir `gunicorn_conf.py`, quedó un cierre de bloque Markdown (` ``` `) en el archivo que provocó un `SyntaxError` al importar el módulo.
- **¿Qué aprendiste al corregirlo?**  
  Que los archivos generados desde celdas deben contener únicamente sintaxis válida del lenguaje o formato correspondiente (sin marcas de Markdown ni comandos mágicos mezclados en el archivo) y que las expresiones regulares de verificación revisan patrones concretos en los archivos.
- **¿Qué harías distinto la próxima vez?**  
  Escribir los archivos de forma limpia y revisar siempre el contenido final del archivo antes de ejecutar la celda de verificación.

---

## 6. Evidencia

- **Commit:** [enlace al commit]
- **Cuaderno ejecutado:** [enlace al cuaderno en tu fork]
- **Presentación:** [https://ijmarquezl.github.io/tecnm-desarrollo-web/presentaciones/sesion33.html](https://ijmarquezl.github.io/tecnm-desarrollo-web/presentaciones/sesion33.html)

**Firma digital:** [FernandaPalomo]
