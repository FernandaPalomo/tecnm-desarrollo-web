# Bitácora de la Sesión 32 — Despliegue en la Nube (Render / Codespaces) y Env Vars

**Materia:** Desarrollo de Aplicaciones Web (DAB-2201)  
**Docente Titular:** MCC. Iván Márquez Larios (`ijmarquezl`)  
**Estudiante:** Fernanda Palomo  
**Matrícula:** 23531112  
**Track:** Python/FastAPI  
**Fecha:** 01/12/2026

---

## 1. Resultado al que llegué

**Resultado esperado:** Tu configuración se verá así

```text
==============================================================================
VERIFICACIÓN DEL RESULTADO · 1 casos · app.py
==============================================================================
✅ 01. La configuración no secreta se expone
------------------------------------------------------------------------------
RESULTADO: 1/1 casos correctos. ¡Resultado logrado!

✅ La configuración obligatoria falla rápido
------------------------------------------------------------------------------
RESULTADO: 1/1 comprobaciones correctas. ¡Resultado logrado!

✅ Variables documentadas
✅ .env fuera del repositorio
------------------------------------------------------------------------------
RESULTADO: 2/2 comprobaciones correctas. ¡Resultado logrado!
```

## 2. Criterios de aceptación

- [x] La configuración no secreta se expone → HTTP 200
- [x] La configuración obligatoria falla rápido
- [x] Variables documentadas
- [x] .env fuera del repositorio

## 3. Mi contrato C-R-E-O

| Elemento | Definición |
| :--- | :--- |
| **Contexto** | FastAPI 0.110+ en Python 3.10+, Pydantic v2, ejecutado en Google Colab; configuración por variables de entorno (Render / Codespaces) |
| **Rol** | Ingeniero DevOps/backend especialista en configuración segura (12-factor app) |
| **Especificación** | `config.py` con `cargar_config()`: `DATABASE_URL` y `SECRET_KEY` obligatorias (falta → `RuntimeError` con el nombre de la variable); `ENTORNO` por defecto `dev`; `DEBUG` por defecto `false` (convertido a booleano); `GET /api/config` → 200 `{"entorno", "debug"}` sin secretos; `.env.example` documentado; `.gitignore` con `.env` |
| **Output** | `config.py`, `.env.example`, `.gitignore` y `app.py` |

### Prompt que utilicé

```text
CONTEXTO: API FastAPI (Python 3.10+) que se desplegará en Render o Codespaces. La configuración llega por variables de entorno. Colab.

ROL: Actúa como ingeniero DevOps/backend especialista en configuración segura (12-factor app).

ESPECIFICACIÓN:
1. config.py define cargar_config() que lee una sola vez:
   - DATABASE_URL y SECRET_KEY (obligatorias; vacías cuentan como faltantes),
   - ENTORNO (por defecto "dev") y DEBUG (por defecto false; acepta true/1/yes).
2. Si falta una obligatoria, lanza RuntimeError con un mensaje que diga cuál falta.
3. Devuelve un objeto inmutable (dataclass frozen) con un método que regrese solo los datos no sensibles.
4. app.py llama cargar_config() al arrancar y expone GET /api/config -> 200 {"entorno", "debug"} sin SECRET_KEY ni DATABASE_URL.
5. .env.example documenta todas las variables sin valores reales y .gitignore excluye .env.

OUTPUT: Solo los cuatro archivos, con comentarios breves.
```

## 4. Decisiones de diseño

- **Estructura:** `config.py` es el único lugar que lee `os.environ`. `app.py` llama `cargar_config()` una vez al arrancar y el resto del código usa ese objeto. La `dataclass(frozen=True)` evita que alguien cambie la configuración en tiempo de ejecución.
- **Decisiones fuera del contrato:** una variable vacía (`SECRET_KEY=`) cuenta como faltante; el error dice **cuáles** faltan; `DEBUG` acepta `true/1/yes/si/on`; y el método `publica()` define en un solo lugar qué se puede mostrar.
- **`.gitignore`:** además de `.env` ignoré `.env.*` pero con excepción `!.env.example`, para que la plantilla sí se suba.
- **Si otro equipo desplegara la API:** con leer `.env.example` sabría exactamente qué variables configurar en Render.

## 5. Errores, hallazgos y correcciones

- **Qué prueba el verificador:** que `/api/config` no muestre `SECRET_KEY` ni su valor, y que `cargar_config()` falle con `RuntimeError` si faltan las variables. Ambas en verde al primer intento.
- **Detalle que tuve que cuidar:** `config.py` **no** debe llamar `cargar_config()` al importarse; si lo hiciera, la comprobación que borra las variables y reimporta el módulo tronaría al importar, antes de llegar al `try`. Por eso la llamada vive en `app.py`.
- **Aprendizaje:** que el arranque falle rápido con un mensaje claro es mejor que arrancar con `SECRET_KEY=None` y firmar tokens con una clave vacía sin que nadie se dé cuenta.
- **La próxima vez:** en lugar de `os.getenv` a mano usaría `pydantic-settings`, que valida tipos y lee el `.env` automáticamente.

## 6. Evidencia

- **Commit:** (se agrega al hacer el commit)
- **Cuaderno ejecutado:** https://github.com/FernandaPalomo/tecnm-desarrollo-web/blob/main/laboratorios/sesion32/sesion32_laboratorio.ipynb
- **Presentación:** https://ijmarquezl.github.io/tecnm-desarrollo-web/presentaciones/sesion32.html

---
**Firma digital:** FernandaPalomo
