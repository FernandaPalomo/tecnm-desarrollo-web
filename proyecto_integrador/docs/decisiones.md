# Decisiones del proyecto

**Equipo:** Fernanda de Jesus Pat Palomo (23531112) · proyecto individual  
**Dominio:** Categoría → Gasto (MisFinanzas)

> Una página por hito. No es un diario: es el registro de las decisiones que explican **por qué** el proyecto es como es.

---

## Hito 1 · Contrato y mock

**Fecha:** 04/12/2026  
**Tag:** `v0.1-hito1`

- **Qué construí:** una API FastAPI en memoria con `Categoria` 1:N `Gasto`, siete rutas (health, listar/crear categorías, listar/crear gastos, consultar/eliminar gasto), OpenAPI en `/docs` y ocho pruebas `pytest` + `TestClient`.
- **Decisión de diseño:** separar los DTOs de entrada (`CategoriaEntrada`, `GastoEntrada`) de los de salida. Las entradas usan `extra="forbid"`, así el cliente no puede mandar `id`, `usuario_id` ni `total` (evita asignación masiva). Las reglas del dominio (monto > 0, fecha no futura) viven en el DTO para que también aparezcan en OpenAPI.
- **Sobre de error uniforme:** tres manejadores (`ErrorAPI`, `RequestValidationError`, `HTTPException` de Starlette) devuelven siempre `{"error":{"codigo","mensaje","detalles?"}}`, incluido el 405 y el 404 de rutas inexistentes.
- **Alternativa descartada:** devolver el formato de error por defecto de FastAPI (`{"detail": ...}`); es distinto para 422 y para 404, y el cliente tendría que manejar dos formas.
- **Trade-off aceptado:** el monto se maneja como `float` redondeado a 2 decimales en lugar de `Decimal`; es más simple de serializar a JSON y suficiente para montos personales, a cambio de posibles errores de redondeo en sumas muy grandes.
- **Qué falta para el Hito 2:** separar router/servicio/repositorio, registro con hash, login con JWT, roles `user`/`admin` y quitar el usuario fijo.

---

## Hito 2 · Capas y seguridad

**Fecha:** 04/12/2026  
**Tag:** `v0.2-hito2`

- **Qué construí:** la API del Hito 1 separada en capas (`routers/` → `services/` → `repositories/`, con `schemas/`, `models/` y `core/`), registro con bcrypt, login con JWT (`sub`, `rol`, `iat`, `exp`), roles `user`/`admin` y diez pruebas nuevas. Las ocho del Hito 1 siguen en verde usando un cliente autenticado.
- **Cómo separé las capas:** el router solo recibe HTTP, valida el DTO y llama al servicio. El servicio aplica las reglas (pertenencia, total acumulado, 403). El repositorio solo guarda y recupera entidades y **no importa FastAPI**. Las excepciones de dominio (`core/excepciones.py`) tampoco dependen de FastAPI; `core/manejadores.py` las traduce al sobre de error.
- **Dónde vive la seguridad:** `core/seguridad.py` (hash bcrypt, emisión y validación del JWT) y `core/dependencias.py` (`get_usuario_actual`). Sin token, con token alterado o firmado con otra clave → **401** con `WWW-Authenticate: Bearer`; recurso de otra persona → **403** (`services/permisos.py`).
- **Qué dependencia inyecté y por qué:** los tres repositorios (`get_repo_usuarios`, `get_repo_categorias`, `get_repo_gastos`) y los servicios se reciben con `Depends`. En las pruebas se cambian por repositorios nuevos con `app.dependency_overrides`, así cada prueba arranca limpia sin tocar los endpoints. En el Hito 3 se cambiará la implementación en memoria por SQLAlchemy sin modificar los routers.
- **Alternativa descartada:** `OAuth2PasswordBearer` con formulario `application/x-www-form-urlencoded`; preferí `HTTPBearer` y un login JSON porque coincide con el contrato de la guía (`{"usuario","password"}`) y es más simple de consumir desde la SPA.
- **Trade-off aceptado:** si no se define `SECRET_KEY`, se genera una clave aleatoria al arrancar; evita tener un secreto en el código, pero los tokens dejan de valer al reiniciar el servidor en desarrollo. En el login se verifica contra un hash de relleno cuando el usuario no existe, para no revelar qué usuarios están registrados por diferencia de tiempo.
- **Qué falta para el Hito 3:** base de datos con SQLAlchemy y Alembic, transacción con rollback al crear/eliminar gastos, búsqueda parametrizada y CORS con lista blanca.

---

## Hito 3 · Persistencia y OWASP

**Fecha:** 04/12/2026  
**Tag:** `v0.3-hito3`

- **Qué construí:** la misma API ahora guarda en SQLite con SQLAlchemy 2.x. Los repositorios en memoria se cambiaron por `repositories/sql.py` sin modificar los routers (solo cambió `core/dependencias.py`). Migración Alembic `0001`, seed (`python -m src.seed`), búsqueda `GET /api/categorias/buscar`, CORS con lista blanca, manejador 500 sin trazas y doce pruebas nuevas (más una de migración).
- **Esquema elegido:** `usuarios` (con `UNIQUE(usuario)` y `CHECK rol`), `categorias` (FK a `usuarios`, columna `total`) y `gastos` (FK a `categorias` con `ON DELETE CASCADE`, `CHECK monto > 0`, índice `(categoria_id, fecha)` para el filtro por mes). En SQLite se activa `PRAGMA foreign_keys=ON` en cada conexión para que las FK se respeten.
- **Operación transaccional y por qué:** registrar un gasto = insertar en `gastos` + sumar a `categorias.total`; eliminarlo = borrar + restar. Si el total quedara desfasado, el reporte de la categoría mentiría. Ambas partes van dentro de `transaccion(db)` (`core/database.py`): `commit` si todo sale bien, `rollback` si algo falla. Los repositorios solo hacen `flush`; la decisión de confirmar es del servicio. La prueba 11 simula una falla al actualizar el total y comprueba que el gasto no queda insertado ni borrado.
- **Cómo se protege la búsqueda:** el texto se pasa como parámetro enlazado (`LIKE ?`) mediante el ORM; nunca se concatena en SQL. Además se escapan `%` y `_` para que no funcionen como comodines y el resultado se limita al dueño (el admin ve todo). `' OR '1'='1` devuelve `{"categorias": []}`.
- **CORS:** `CORSMiddleware` con la lista de `CORS_ORIGENES` (se descarta `*` aunque alguien lo ponga), solo métodos `GET/POST/DELETE/OPTIONS` y cabeceras `Authorization`/`Content-Type`.
- **Migración:** las pruebas crean cada base temporal con `alembic upgrade head` (no con `create_all`), así la migración se prueba en cada ejecución; `test_migraciones.py` comprueba también `downgrade base`.
- **Alternativa descartada:** calcular el total de la categoría siempre con `SUM` y no guardarlo. Es más simple, pero la guía pide una operación compuesta con transacción; el total del **mes** sí se calcula con `SUM` en la consulta, y el total **acumulado** se guarda para no recorrer todos los gastos al listar categorías.
- **Trade-off aceptado:** `Numeric(12,2)` con `asdecimal=False` devuelve `float`; en SQLite se guarda como REAL. Es suficiente para montos personales y mantiene el contrato JSON del Hito 1, a cambio de no usar `Decimal` exacto.
- **Qué falta para el Hito 4:** SPA en HTML/CSS/JS (login, lista, formulario, eliminar), servir el frontend desde FastAPI, Dockerfile y prueba E2E del flujo completo.

---

## Hito 4 · Producto

**Fecha:** [DD/MM/AAAA]  
**Tag:** `v1.0-final`

- **Qué construí:** [resumen]
- **Decisión de diseño:** [SPA, Dockerfile, demo]
- **Alternativa descartada:** [ ]
- **Trade-off aceptado:** [ ]
- **Qué haría con una semana más:** [sin implementarlo]

---

## Uso de IA

| Hito | Consulta | Qué acepté | Qué corregí |
| :--- | :--- | :--- | :--- |
| 1 | Asistente de IA: estructura del sobre de error y validación de fecha no futura con Pydantic v2 | Manejadores de excepción y `field_validator` | Convertir los errores de Pydantic a `{campo, mensaje}` porque `exc.errors()` puede traer objetos no serializables |
| 2 | Asistente de IA: estructura de capas con `Depends` y validación de JWT con PyJWT | Separación router/servicio/repositorio y `dependency_overrides` en pruebas | Cambié `HTTPBearer(auto_error=True)` por `auto_error=False` para responder 401 (y no 403) cuando falta el token, y agregué el hash de relleno en el login |
| 3 | Asistente de IA: transacción con SQLAlchemy, configuración de Alembic para pruebas y prueba de rollback con `monkeypatch` | Context manager `transaccion`, `env.py` que lee la URL de la configuración y bases temporales por prueba | Usar fechas por rango (`>=` inicio y `<` fin de mes) en lugar de `strftime`, que solo existe en SQLite; escapar `%` y `_` en la búsqueda |
| 4 | [ ] | [ ] | [ ] |
