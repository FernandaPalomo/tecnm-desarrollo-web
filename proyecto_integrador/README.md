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
- **Usuario:** en el Hito 1 se usa un usuario fijo (`usuario_id = 1`).
- **Fuera de alcance:** presupuestos, ingresos, varias monedas, gráficas, exportar a Excel, subir tickets.

## 3. Stack

- **Backend:** FastAPI + Pydantic v2
- **Almacenamiento:** en memoria (Hito 1)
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

| Método | Ruta | Qué hace | Respuesta |
| :--- | :--- | :--- | :--- |
| GET | `/health` | Estado del servicio | 200 `{"status":"ok"}` |
| GET | `/api/categorias` | Lista las categorías del usuario | 200 `{"categorias":[...]}` |
| POST | `/api/categorias` | Crea una categoría | 201 / 422 |
| GET | `/api/categorias/{id}/gastos?mes=AAAA-MM` | Lista los gastos y su total | 200 / 404 / 422 |
| POST | `/api/categorias/{id}/gastos` | Registra un gasto | 201 / 404 / 422 |
| GET | `/api/gastos/{id}` | Consulta un gasto | 200 / 404 |
| DELETE | `/api/gastos/{id}` | Elimina un gasto | 204 / 404 |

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

Códigos: `validacion` (422), `no_encontrado` (404), `metodo_no_permitido` (405).

## 6. Demo (3 minutos)

1. Abrir `/docs`.
2. `POST /api/categorias` con `{"nombre":"Comida"}`.
3. `POST /api/categorias/1/gastos` con un gasto.
4. `GET /api/categorias/1/gastos?mes=AAAA-MM`.
5. `DELETE /api/gastos/1` y luego `GET /api/gastos/1` → 404.
6. `POST /api/categorias` con `{}` → 422 con el sobre de error.
7. `pytest -q` → 8 pruebas en verde.

## 7. Hitos y etiquetas

| Hito | Fecha | Tag | Estado |
| :--- | :--- | :--- | :--- |
| 1. Contrato y mock | Sesión 10 | `v0.1-hito1` | [x] |
| 2. Capas y seguridad | Sesión 20 | `v0.2-hito2` | [ ] |
| 3. Persistencia y OWASP | Sesión 30 | `v0.3-hito3` | [ ] |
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
