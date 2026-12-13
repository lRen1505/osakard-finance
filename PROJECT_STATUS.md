# Estado de Osakard Finance

Actualización del 13 de diciembre de 2026 en `feature/credit-card-model`. La API permite listar bancos y tarjetas activos, consultar el detalle por ID y filtrar las tarjetas por banco.

## Implementación comprobada por el asistente

La revisión estática del código y del [diccionario de datos](docs/07-modelo-de-datos.md) confirmó los siguientes avances.

- `Bank.credit_cards` y `CreditCard.bank` forman una relación bidireccional mediante `back_populates`. Cada tarjeta pertenece a un banco. La restricción `UNIQUE (bank_id, slug)` evita duplicados dentro de cada banco.
- Alembic importa `backend.app.models`, que registra ambos modelos en los metadatos compartidos de SQLAlchemy.
- La revisión inicial `e8e6c20ff33a` crea `banks`. El seed idempotente contempla BCP, Interbank, BBVA, Scotiabank y Banco Falabella.
- La segunda revisión, `54a50b01ad55`, crea los 11 campos de `credit_cards`, sus claves y la restricción compuesta. Habilita RLS y revoca privilegios sobre la tabla.
- La tercera revisión, `4cc94c6387c0`, habilita RLS en `banks` y `alembic_version`. Revoca privilegios de `PUBLIC`, `anon` y `authenticated` sobre esas tablas y las dos secuencias de identidad del catálogo. Su reversión conserva estas restricciones.

### Esquema de respuesta de tarjetas

La revisión estática de [CreditCardResponse](backend/app/schemas/credit_card.py) confirmó que `from_attributes=True` permite leer los atributos del modelo ORM. La respuesta incluye nueve campos y excluye las fechas de auditoría y la relación `bank`. Los campos `payment_network`, `card_segment`, `product_url` e `image_url` deben estar presentes y admiten `null`.

### Repositorio de tarjetas

La revisión estática de [CreditCardRepository](backend/app/repositories/credit_card_repository.py) confirmó que ambas consultas usan la relación `CreditCard.bank` y exigen que la tarjeta y su banco estén activos. El repositorio recibe una sesión de SQLAlchemy y solo define consultas de lectura.

- `get_all(bank_id=None)` admite un filtro por banco y ordena por nombre y luego por `card_id`. Devuelve una lista vacía si ninguna tarjeta cumple los filtros.
- `get_by_id(card_id)` devuelve una instancia de `CreditCard` o `None` si la tarjeta no existe, está inactiva o pertenece a un banco inactivo.

### Servicio de tarjetas

La revisión estática de [CreditCardService](backend/app/services/credit_card_service.py) confirmó que el servicio entrega la sesión a `CreditCardRepository` y delega ambas consultas. `get_all_credit_cards()` conserva el filtro opcional por banco y devuelve una lista vacía cuando no hay coincidencias. `get_credit_card_by_id()` devuelve `None` para tarjetas inexistentes u ocultas.

### API de tarjetas

El asistente revisó estáticamente el [router](backend/app/api/v1/credit_cards.py) y su [registro en FastAPI](backend/app/main.py). Ambas rutas reciben la sesión mediante `Depends(get_db)` y delegan las consultas en `CreditCardService`.

- `GET /api/v1/credit-cards/` devuelve una lista de `CreditCardResponse`. El filtro `bank_id` es opcional y, si se envía, debe ser un entero positivo (`Query(default=None, gt=0)`).
- `GET /api/v1/credit-cards/{card_id}` requiere un entero positivo (`Path(..., gt=0)`) y devuelve una tarjeta o un 404 con `{"detail":"Credit card not found"}`. OpenAPI declara la descripción del 404. Queda por añadir el esquema y un ejemplo del cuerpo.

La revisión estática confirmó que el router de tarjetas aplica ambas restricciones antes de llamar al servicio. El router de bancos conserva su comportamiento anterior: admite identificadores enteros sin exigir que sean positivos. Queda pendiente homogeneizar esa validación.

## Verificaciones manuales del desarrollador

Tras incorporar `gt=0`, el desarrollador confirmó 10/10 casos de validación. El listado sin filtro y los filtros por banco existente e inexistente devolvieron 200. Una tarjeta inexistente con ID positivo devolvió 404. Los valores `0`, `-5` y `ABC` devolvieron 422 para cada uno de los dos parámetros.

El desarrollador repitió los ocho casos HTTP descritos a continuación con resultado satisfactorio (8/8). Confirmó el rollback y la ausencia de advertencias de Starlette. La incorporación de estas pruebas a una suite persistente de pytest sigue pendiente.

El 13 de diciembre, el desarrollador confirmó la compilación e importación del router y el registro de ambas rutas en Swagger. Obtuvo HTTP 200 para el listado vacío y los filtros por banco existente e inexistente, 404 para una tarjeta inexistente y 422 para el parámetro inválido `ABC`.

El desarrollador ejecutó manualmente ocho casos de integración con TestClient y registros temporales. Pasaron el listado de tarjetas activas, la exclusión de tarjetas inactivas, la exclusión de bancos inactivos, el filtro por banco, la consulta por ID, la serialización JSON, la consulta de tarjetas ocultas por ID y la limpieza de datos. La ejecución terminó con `Rollback completed` y `All HTTP integration tests passed`.

El desarrollador confirmó la compilación e importación de `CreditCardService`. Pasaron los seis casos manuales del servicio: listado, exclusión de tarjetas inactivas, filtro por banco, consulta por ID, tarjeta oculta por ID y tarjeta inexistente. La ejecución terminó con `Rollback completed` y `All service tests passed`. La automatización de estos casos sigue pendiente.

El 12 de diciembre, el desarrollador reportó que el repositorio superó las comprobaciones de compilación, importación y consultas sin registros. También pasaron seis casos manuales contra PostgreSQL: listado de tarjetas activas, exclusión de tarjetas inactivas, exclusión de bancos inactivos, filtro por banco, consulta por ID y exclusión de tarjetas ocultas por ID. La ejecución terminó con `Rollback completed` y `All repository tests passed`. La automatización de estos casos sigue pendiente.

El desarrollador confirmó la conexión a Supabase, la configuración del ORM y la aplicación de la segunda migración. Reportó las siguientes verificaciones.

- Validación de RLS y privilegios de acceso, incluidos SELECT, INSERT, UPDATE y DELETE en `credit_cards`.
- Pruebas de regresión de las consultas de bancos mediante Swagger.
- Pruebas manuales de integridad en Supabase sin errores reportados y comprobación de que no quedaron registros de prueba.

El asistente revisó los archivos y el historial de Git. La revisión local no incluyó consultas a Supabase, ejecución de migraciones ni repetición de las pruebas manuales.

Para el esquema de tarjetas, el desarrollador reportó que completó satisfactoriamente la compilación con `compileall`, la importación de `CreditCardResponse`, la validación de un objeto `CreditCard` con `model_validate()`, la conversión con `model_dump_json()` y la serialización de valores nulos como `null`.

## Compatibilidad de TestClient

El 13 de diciembre, el desarrollador simuló la instalación de httpx2 y luego instaló las dependencias de forma controlada. Confirmó que `pip check` terminó sin dependencias rotas y que pudo importar TestClient sin la `StarletteDeprecationWarning`. El endpoint `GET /api/v1/health` respondió HTTP 200. Los ocho casos de integración HTTP volvieron a pasar y el desarrollador confirmó el rollback y la limpieza de registros temporales.

El asistente comprobó mediante los metadatos de `.venv` que las versiones de [requirements.txt](backend/requirements.txt) coinciden con las instaladas. Las únicas incorporaciones fueron `httpx2==2.18.1`, `httpcore2==2.18.1` y `truststore==0.10.5`.

## Metodología de desarrollo guiado

El desarrollador escribe el código y ejecuta las operaciones de base de datos. El asistente revisa, explica y documenta los avances. Al aprobarse cada bloque, el asistente prepara el commit por responsabilidad, hace push y verifica la sincronización con GitHub según [AGENTS.md](AGENTS.md).

## Pendientes

Quedan pendientes la homogeneización de identificadores en el router de bancos, la incorporación de los casos de validación y regresión HTTP a pytest y la configuración definitiva de roles de mínimo privilegio.

El [roadmap](docs/08-roadmap.md) mantiene las etapas de versionado de condiciones financieras, fuentes, ETL, comparación, recomendación, simulación, frontend, CI/CD, despliegue, IA y Cloud Analytics.
