# Bitácora de la Sesión 24 — Migraciones de Base de Datos con Alembic / Phinx

**Materia:** Desarrollo de Aplicaciones Web (DAB-2201)  
**Docente Titular:** MCC. Iván Márquez Larios (`ijmarquezl`)  
**Estudiante:** Fernanda Palomo  
**Matrícula:** 23531112  
**Track:** Python/FastAPI  
**Fecha:** 01/12/2026

---

## 1. Resultado al que llegué

**Resultado esperado:** Tu migración se verá así

```text
✅ El modelo Libro existe
✅ Alembic está configurado
✅ Env.py conoce los metadatos
------------------------------------------------------------------------------
RESULTADO: 3/3 comprobaciones correctas. ¡Resultado logrado!

✅ La migración crea y revierte la tabla libros
------------------------------------------------------------------------------
RESULTADO: 1/1 comprobaciones correctas. ¡Resultado logrado!
```

## 2. Criterios de aceptación

- [x] El modelo Libro existe
- [x] Alembic está configurado
- [x] Env.py conoce los metadatos
- [x] La migración crea y revierte la tabla libros

## 3. Mi contrato C-R-E-O

| Elemento | Definición |
| :--- | :--- |
| **Contexto** | FastAPI 0.110+ en Python 3.10+, Pydantic v2, ejecutado en Google Colab, SQLAlchemy 2.0 y Alembic sobre SQLite (`biblioteca.db`) |
| **Rol** | Ingeniero backend senior especialista en bases de datos y migraciones versionadas |
| **Especificación** | `modelos.py` con `Base` y `Libro` (id, titulo VARCHAR(80), anio); migración `0001` con `op.create_table`/`op.drop_table` y `down_revision = None`; `alembic.ini` apuntando a SQLite y a `migrations`; `env.py` con `target_metadata = Base.metadata` y modo online/offline |
| **Output** | Los cuatro archivos completos, sin `create_all` en ningún lado |

### Prompt que utilicé

```text
CONTEXTO: Proyecto FastAPI (Python 3.10+) con SQLAlchemy 2.0 y SQLite (biblioteca.db). Se trabaja en Colab y las migraciones se manejan con Alembic, no con create_all.

ROL: Actúa como ingeniero backend senior especialista en bases de datos y migraciones versionadas.

ESPECIFICACIÓN:
1. modelos.py: Base (DeclarativeBase) y modelo Libro con id (PK), titulo (String(80), no nulo) y anio (Integer, no nulo).
2. alembic.ini: script_location = migrations, sqlalchemy.url = sqlite:///biblioteca.db y prepend_sys_path = . para que env.py pueda importar modelos.
3. migrations/env.py: target_metadata = Base.metadata, con run_migrations_offline y run_migrations_online.
4. migrations/versions/0001_crear_libros.py: revision "0001", down_revision None; upgrade crea la tabla con op.create_table y downgrade la elimina con op.drop_table.
5. downgrade debe deshacer exactamente lo que hizo upgrade.

OUTPUT: Solo el contenido de los cuatro archivos, cada uno en su bloque, con comentarios breves.
```

## 4. Decisiones de diseño

- **Estructura:** separé el modelo ORM (`modelos.py`) de la migración. El modelo describe la tabla y la migración es la que la crea; por eso en ningún archivo uso `Base.metadata.create_all`.
- **Decisión fuera del contrato:** agregué `prepend_sys_path = .` en `alembic.ini` porque sin eso `env.py` no encuentra `modelos.py` al correr `alembic` desde la terminal. También puse `render_as_batch=True`, ya que SQLite no soporta todos los `ALTER TABLE` y las siguientes migraciones (agregar o renombrar columnas) lo van a necesitar.
- **Validación:** aquí no hay endpoints; la validación es que `titulo` y `anio` sean `NOT NULL` desde el esquema.
- **Si otro equipo usara la base:** cada cambio de esquema tendría que llegar como una migración nueva (`0002`, `0003`...) y nunca editando la `0001` que ya se aplicó.

## 5. Errores, hallazgos y correcciones

- **Lo que el verificador no prueba:** la comprobación de la migración usa un `op` falso que solo registra las llamadas, así que no confirma que Alembic realmente funcione. Por eso agregué una celda extra que ejecuta `alembic upgrade head` y `alembic downgrade base` de verdad:
  ```text
  $ alembic upgrade head
  INFO  [alembic.runtime.migration] Running upgrade  -> 0001, crear tabla libros
  CREATE TABLE libros (id INTEGER NOT NULL, titulo VARCHAR(80) NOT NULL, anio INTEGER NOT NULL, PRIMARY KEY (id))
  $ alembic downgrade base
  INFO  [alembic.runtime.migration] Running downgrade 0001 -> , crear tabla libros
  tablas: ['alembic_version'] -> libros ya no existe
  ```
- **Aprendizaje:** el `downgrade` no deja residuos de `libros`; lo único que queda es la tabla `alembic_version`, que es de Alembic y es la que lleva el control de la versión aplicada.
- **La próxima vez:** generaría la migración con `alembic revision -m "..."` en lugar de escribir el archivo a mano, para que el encabezado y el identificador salgan solos.

## 6. Evidencia

- **Commit:** (se agrega al hacer el commit)
- **Cuaderno ejecutado:** https://github.com/FernandaPalomo/tecnm-desarrollo-web/blob/main/laboratorios/sesion24/sesion24_laboratorio.ipynb
- **Presentación:** https://ijmarquezl.github.io/tecnm-desarrollo-web/presentaciones/sesion24.html

---
**Firma digital:** FernandaPalomo
