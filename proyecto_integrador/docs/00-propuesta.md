# Propuesta del Proyecto Integrador

**Curso:** Desarrollo de Aplicaciones Web (DAB-2201)  
**Proyecto:** MisFinanzas  
**Equipo:** Fernanda de Jesus Pat Palomo (23531112) · proyecto individual  
**Dominio elegido:** Categoría → Gasto  
**Repositorio:** https://github.com/FernandaPalomo/tecnm-desarrollo-web/tree/main/proyecto_integrador  
**Fecha:** 04/12/2026

---

## 1. Problema y usuario

Muchas personas (estudiantes, trabajadores jóvenes) no saben en qué se les va el dinero cada mes.
MisFinanzas permite registrar cada gasto dentro de una categoría propia (Comida, Transporte, Renta…)
y consultar cuánto se gastó por categoría en un mes. Es útil porque convierte gastos sueltos en un
reporte mensual sencillo, sin hojas de cálculo ni aplicaciones complejas.

## 2. Entidades

### Entidad principal: Categoria

| Campo | Tipo | Obligatorio | Regla |
| :--- | :--- | :---: | :--- |
| id | entero | sí | generado por el servidor |
| nombre | texto | sí | 1–50 caracteres, sin espacios sobrantes |
| total | decimal | sí | calculado por el servidor (suma de sus gastos) |
| usuario_id | entero | sí | dueño del registro |

### Entidad secundaria: Gasto

| Campo | Tipo | Obligatorio | Regla |
| :--- | :--- | :---: | :--- |
| id | entero | sí | generado por el servidor |
| categoria_id | entero | sí | llave foránea a `categorias.id` |
| monto | decimal | sí | `> 0` y `≤ 1,000,000`, redondeado a 2 decimales |
| fecha | fecha | sí | no puede ser futura |
| descripcion | texto | no | máximo 200 caracteres |

### Usuario

| Campo | Tipo | Regla |
| :--- | :--- | :--- |
| id | entero | generado por el servidor |
| usuario | texto | único, 3–30 caracteres |
| password_hash | texto | nunca se devuelve |
| rol | texto | `user` o `admin` |

**Relación:** Categoria 1 → N Gasto.

## 3. Endpoints

| # | Método | Ruta | Qué hace | Auth | Hito |
| :---: | :--- | :--- | :--- | :---: | :---: |
| 1 | POST | `/api/registro` | Crea usuario | No | 2 |
| 2 | POST | `/api/token` | Login y JWT | No | 2 |
| 3 | GET | `/api/categorias` | Lista las mías (admin: todas) | Sí | 1* |
| 4 | POST | `/api/categorias` | Crea categoría | Sí | 1* |
| 5 | GET | `/api/categorias/{id}/gastos?mes=AAAA-MM` | Lista gastos y total del mes | Sí | 1* |
| 6 | POST | `/api/categorias/{id}/gastos` | Registra gasto | Sí | 1* |
| 7 | GET | `/api/gastos/{id}` | Consulta gasto | Sí | 1* |
| 8 | DELETE | `/api/gastos/{id}` | Elimina gasto (dueño o admin) | Sí | 1* |
| 9 | GET | `/health` | Estado | No | 1* |
| 10 | GET | `/api/categorias/buscar?texto=` | Búsqueda por nombre | Sí | 3 |

> En el Hito 1 se usa un usuario fijo; la autenticación real llega en el Hito 2.

## 4. Reglas de negocio

1. El monto debe ser mayor que cero (y no mayor a 1,000,000).
2. La fecha del gasto no puede ser futura.
3. Cada persona solo ve sus categorías y gastos; el admin ve todo.
4. Solo el dueño o un admin puede eliminar un gasto (si no, 403).
5. El total del mes se calcula en la consulta (`?mes=AAAA-MM`) y la categoría guarda su total acumulado, actualizado en la misma transacción que crea o elimina el gasto.

## 5. Casos de prueba del Hito 1

| # | Caso | Entrada | Resultado esperado |
| :---: | :--- | :--- | :--- |
| 1 | Crear principal válido | `{"nombre":"Transporte"}` | 201 con `id` |
| 2 | Crear principal inválido | `{}` | 422 con sobre de error |
| 3 | Listar principales | — | 200 con lista |
| 4 | Crear hijo válido | `{"monto":150.5,"fecha":"2026-11-20"}` | 201 |
| 5 | Hijo de un padre inexistente | categoría 999 | 404 |
| 6 | Listar hijos (con filtro por mes) | `?mes=2026-10` | 200 con lista y total |
| 7 | Eliminar hijo y consultarlo | gasto 1 | 204 y luego 404 |
| 8 | Método no permitido | `PATCH /api/gastos/1` | 405 |

## 6. Riesgos y mitigación

| Riesgo | Probabilidad | Impacto | Mitigación |
| :--- | :---: | :---: | :--- |
| Trabajar sola concentra toda la carga | media | alto | Avanzar por hito con pruebas automáticas; nada se integra sin pruebas en verde |
| Errores de redondeo con dinero | media | medio | Validar y redondear a 2 decimales en el DTO; documentar el trade-off |
| Configurar mal JWT o CORS | baja | alto | Seguir la guía, probar 401/403 y CORS con pruebas específicas |

## 7. Plan por hito

| Hito | Qué tendremos listo | Responsable principal |
| :--- | :--- | :--- |
| 1 | Mock API, OpenAPI, 8 pruebas | Fernanda Pat |
| 2 | Capas, registro/login, JWT, roles, 10 pruebas | Fernanda Pat |
| 3 | SQLite + SQLAlchemy + Alembic, transacción, SQLi/CORS, 12 pruebas | Fernanda Pat |
| 4 | SPA, Dockerfile, demo | Fernanda Pat |

## 8. Roles y compromiso

| Integrante | Rol principal | Horas estimadas por semana | Commits por hito |
| :--- | :--- | :---: | :---: |
| Fernanda de Jesus Pat Palomo | Backend, datos, frontend y calidad | 6 | ≥ 1 |

- [x] Leí la guía oficial.
- [x] Acepto el alcance y las reglas.
- [x] Me comprometo a tener al menos un commit por hito.

## 9. Declaración de alcance

- [x] Usa **2 entidades de negocio + usuario**.
- [x] Tiene **8–10 endpoints**.
- [x] No incluye pagos, chat, tiempo real, IA, apps móviles ni APIs externas.
- [x] Usa el stack permitido (FastAPI, SQLite, SQLAlchemy, Alembic, HTML/CSS/JS vanilla).
- [x] No copia el dominio ni el código de los laboratorios.

**Firma:** Fernanda de Jesus Pat Palomo
