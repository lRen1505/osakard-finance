# Estado de Osakard Finance

Actualización del 12 de diciembre de 2026 en `feature/credit-card-model`. La API de bancos permite listar bancos activos y consultarlos por ID. Las tarjetas ya cuentan con modelo ORM, esquema de respuesta y repositorio de lectura. Sus endpoints siguen pendientes.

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

## Verificaciones manuales del desarrollador

El 12 de diciembre, el desarrollador reportó que el repositorio superó las comprobaciones de compilación, importación y consultas sin registros. También pasaron seis casos manuales contra PostgreSQL: listado de tarjetas activas, exclusión de tarjetas inactivas, exclusión de bancos inactivos, filtro por banco, consulta por ID y exclusión de tarjetas ocultas por ID. La ejecución terminó con `Rollback completed` y `All repository tests passed`. La automatización de estos casos sigue pendiente.

El desarrollador confirmó la conexión a Supabase, la configuración del ORM y la aplicación de la segunda migración. Reportó las siguientes verificaciones.

- Validación de RLS y privilegios de acceso, incluidos SELECT, INSERT, UPDATE y DELETE en `credit_cards`.
- Pruebas de regresión de las consultas de bancos mediante Swagger.
- Pruebas manuales de integridad en Supabase sin errores reportados y comprobación de que no quedaron registros de prueba.

El asistente revisó los archivos y el historial de Git. La revisión local no incluyó consultas a Supabase, ejecución de migraciones ni repetición de las pruebas manuales.

Para el esquema de tarjetas, el desarrollador reportó que completó satisfactoriamente la compilación con `compileall`, la importación de `CreditCardResponse`, la validación de un objeto `CreditCard` con `model_validate()`, la conversión con `model_dump_json()` y la serialización de valores nulos como `null`.

## Metodología de desarrollo guiado

El desarrollador escribe el código y ejecuta las operaciones de base de datos. El asistente revisa, explica y documenta los avances. Al aprobarse cada bloque, el asistente prepara el commit por responsabilidad, hace push y verifica la sincronización con GitHub según [AGENTS.md](AGENTS.md).

## Pendientes

La siguiente actividad propuesta es implementar la capa de servicio de tarjetas, previa aprobación. Quedan pendientes los endpoints de tarjetas, la validación de respuestas HTTP, las pruebas automatizadas y la configuración definitiva de roles de mínimo privilegio.

El [roadmap](docs/08-roadmap.md) mantiene las etapas de versionado de condiciones financieras, fuentes, ETL, comparación, recomendación, simulación, frontend, CI/CD, despliegue, IA y Cloud Analytics.
