# Proyecto Integrador · MisFinanzas

**Curso:** Desarrollo de Aplicaciones Web (DAB-2201)  
**Integrante:** Fernanda de Jesus Pat Palomo · Matrícula 23531112 (proyecto individual)  
**Dominio elegido:** Categoría → Gasto  
**Repositorio:** https://github.com/FernandaPalomo/tecnm-desarrollo-web/tree/main/proyecto_integrador  
**Docente:** MCC. Iván Márquez Larios (ijmarquezl)

Guía oficial del proyecto: [GUIA.md](GUIA.md)

## 1. ¿Qué resuelve?

MisFinanzas ayuda a una persona a saber en qué se le va el dinero. Cada quien crea sus propias
categorías (Comida, Transporte, Renta…), registra sus gastos dentro de ellas y consulta el total
gastado por categoría en un mes. Está pensado para estudiantes y trabajadores que quieren un
reporte mensual sencillo sin usar hojas de cálculo.

## 2. Alcance

- **Entidad principal:** `Categoria` (`id`, `nombre`, `total`, `usuario_id`)
- **Entidad secundaria:** `Gasto` (`id`, `categoria_id`, `monto`, `fecha`, `descripcion`)
- **Reglas:** `monto > 0`; la fecha no puede ser futura; el total del mes se calcula en la consulta.
- **Usuario:** registro, login con JWT y rol `user`/`admin`. Cada quien ve solo lo suyo; el admin ve todo.
- **Fuera de alcance:** presupuestos, ingresos, varias monedas, gráficas, exportar a Excel, subir tickets.

## 3. Stack

- **Backend:** FastAPI + Pydantic v2
- **Arquitectura:** router → servicio → repositorio con inyección de dependencias (`Depends`)
- **Seguridad:** bcrypt para contraseñas, JWT HS256 con expiración (PyJWT)
- **Base de datos:** SQLite (`sqlite:///proyecto.db`) con SQLAlchemy 2.x
- **Migraciones:** Alembic (`migrations/versions/0001_esquema_inicial.py`)
- **OWASP:** consultas parametrizadas, CORS con lista blanca, errores sin trazas, secretos en `.env`
- **Frontend:** HTML, CSS y JavaScript vanilla (Hito 4)
- **Pruebas:** pytest + httpx (`TestClient`)

## 4. Cómo ejecutarlo

Todos los comandos se ejecutan dentro de `proyecto_integrador/`.

### Instalación

```bash
python -m venv .venv
source .venv/bin/activate        # En Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Variables de entorno

Copia `.env.example` a `.env` y completa:

```env
DATABASE_URL=sqlite:///proyecto.db
SECRET_KEY=cambia-esta-clave
JWT_MINUTOS=30
CORS_ORIGENES=http://127.0.0.1:8000,http://localhost:8000,https://app.ejemplo.com
ADMIN_USUARIO=admin
ADMIN_PASSWORD=cambia-esta-contrasena
DEMO_PASSWORD=cambia-esta-contrasena
```

### Base de datos

```bash
alembic upgrade head      # crea las tablas usuarios, categorias y gastos
python -m src.seed        # crea el admin y el usuario "demo" con 3 categorías y 5 gastos
alembic downgrade base    # (opcional) revierte el esquema
```

### Servidor

```bash
uvicorn src.main:app --reload --port 8000
```

Abre http://127.0.0.1:8000/docs.

### Pruebas

```bash
pytest -q
```

## 5. Endpoints

| Método | Ruta | Qué hace | Auth | Respuesta |
| :--- | :--- | :--- | :---: | :--- |
| POST | `/api/registro` | Crea un usuario (rol `user`) | No | 201 / 409 / 422 |
| POST | `/api/token` | Login, devuelve JWT | No | 200 / 401 |
| GET | `/api/categorias` | Lista las mías; admin ve todas | Sí | 200 / 401 |
| POST | `/api/categorias` | Crea una categoría | Sí | 201 / 401 / 422 |
| GET | `/api/categorias/{id}/gastos?mes=AAAA-MM` | Lista los gastos y su total | Sí | 200 / 401 / 403 / 404 / 422 |
| POST | `/api/categorias/{id}/gastos` | Registra un gasto | Sí | 201 / 401 / 403 / 404 / 422 |
| GET | `/api/gastos/{id}` | Consulta un gasto | Sí | 200 / 401 / 403 / 404 |
| DELETE | `/api/gastos/{id}` | Elimina un gasto (dueño o admin) | Sí | 204 / 401 / 403 / 404 |
| GET | `/api/categorias/buscar?texto=` | Busca mis categorías por nombre | Sí | 200 / 401 / 422 |
| GET | `/health` | Estado del servicio | No | 200 `{"status":"ok"}` |

Las rutas con Auth requieren `Authorization: Bearer <access_token>`. En Swagger usa el botón **Authorize**.

### Autenticación

```http
POST /api/registro
{"usuario": "ana", "password": "secreta123"}
→ 201 {"id": 1, "usuario": "ana", "rol": "user"}

POST /api/token
{"usuario": "ana", "password": "secreta123"}
→ 200 {"access_token": "eyJhbGciOi...", "token_type": "bearer", "rol": "user"}
```

### Ejemplo

```http
POST /api/categorias/1/gastos
Content-Type: application/json

{"monto": 150.50, "fecha": "2026-11-20", "descripcion": "Despensa semanal"}
```

```json
201 Created
{"id": 1, "categoria_id": 1, "monto": 150.5, "fecha": "2026-11-20", "descripcion": "Despensa semanal"}
```

```http
GET /api/categorias/1/gastos?mes=2026-11
```

```json
200 OK
{"gastos": [{"id": 1, "categoria_id": 1, "monto": 150.5, "fecha": "2026-11-20", "descripcion": "Despensa semanal"}],
 "mes": "2026-11", "total": 150.5}
```

### Sobre de error

Todos los errores usan la misma forma:

```json
422 Unprocessable Entity
{"error": {"codigo": "validacion", "mensaje": "Los datos enviados no son válidos",
           "detalles": [{"campo": "monto", "mensaje": "Input should be greater than 0"}]}}
```

Códigos: `no_autenticado` (401), `prohibido` (403), `no_encontrado` (404), `metodo_no_permitido` (405), `conflicto` (409), `validacion` (422), `error_interno` (500, sin trazas).

### Esquema

```text
usuarios   (id PK, usuario UNIQUE, password_hash, rol CHECK user|admin)
categorias (id PK, nombre, total NUMERIC(12,2), usuario_id FK → usuarios.id)
gastos     (id PK, categoria_id FK → categorias.id, monto NUMERIC(12,2) CHECK > 0, fecha, descripcion)
```

Registrar o eliminar un gasto y actualizar `categorias.total` ocurre en **una sola transacción**: si la segunda parte falla se hace rollback de todo.

## 6. Demo (3 minutos)

1. `alembic upgrade head` y `python -m src.seed`.
2. Iniciar sesión como `demo`, crear una categoría y reiniciar el servidor.
3. Listar y comprobar que el dato sigue.
4. `GET /api/categorias/buscar?texto=com` y luego `?texto=' OR '1'='1` → lista vacía.
5. Mostrar el rollback (`tests/test_hito3.py::test_11`).
6. Preflight CORS desde `https://app.ejemplo.com` (permitido) y desde otro origen (rechazado).
7. `pytest -q` → 31 pruebas en verde (8 + 10 + 12 + migración).

## 7. Hitos y etiquetas

| Hito | Fecha | Tag | Estado |
| :--- | :--- | :--- | :--- |
| 1. Contrato y mock | Sesión 10 | `v0.1-hito1` | [x] |
| 2. Capas y seguridad | Sesión 20 | `v0.2-hito2` | [x] |
| 3. Persistencia y OWASP | Sesión 30 | `v0.3-hito3` | [x] |
| 4. Producto | Sesión 40 | `v1.0-final` | [ ] |

## 8. Decisiones y evidencias

- Decisiones por hito: [docs/decisiones.md](docs/decisiones.md)
- Propuesta: [docs/00-propuesta.md](docs/00-propuesta.md)
- Acuerdo de trabajo: [docs/equipo.md](docs/equipo.md)
- Checkpoints: `docs/checkpoint-0X.md`
- Evidencias: `docs/evidencias/`

## 9. IA y autoría

- El código fue comprendido y probado por la autora.
- Las consultas a IA están documentadas en `docs/decisiones.md`.
- No se copió código de otro equipo ni del docente sin citar.
- No hay secretos ni datos personales en el repositorio.
