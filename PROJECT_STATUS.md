# Estado de Osakard Finance

Actualización del 11 de diciembre de 2026 en `feature/credit-card-model`. La API de bancos permite listar bancos activos y consultarlos por ID. La capa de persistencia de tarjetas está implementada. Su API sigue pendiente.

## Implementación comprobada por el asistente

La revisión estática del código y del [diccionario de datos](docs/07-modelo-de-datos.md) confirmó los siguientes avances.

- `Bank.credit_cards` y `CreditCard.bank` forman una relación bidireccional mediante `back_populates`. Cada tarjeta pertenece a un banco. La restricción `UNIQUE (bank_id, slug)` evita duplicados dentro de cada banco.
- Alembic importa `backend.app.models`, que registra ambos modelos en los metadatos compartidos de SQLAlchemy.
- La revisión inicial `e8e6c20ff33a` crea `banks`. El seed idempotente contempla BCP, Interbank, BBVA, Scotiabank y Banco Falabella.
- La segunda revisión, `54a50b01ad55`, crea los 11 campos de `credit_cards`, sus claves y la restricción compuesta. Habilita RLS y revoca privilegios sobre la tabla.
- La tercera revisión, `4cc94c6387c0`, habilita RLS en `banks` y `alembic_version`. Revoca privilegios de `PUBLIC`, `anon` y `authenticated` sobre esas tablas y las dos secuencias de identidad del catálogo. Su reversión conserva estas restricciones.

## Verificaciones manuales del desarrollador

El desarrollador confirmó la conexión a Supabase, la configuración del ORM y la aplicación de la segunda migración. Reportó las siguientes verificaciones.

- Validación de RLS y privilegios de acceso, incluidos SELECT, INSERT, UPDATE y DELETE en `credit_cards`.
- Pruebas de regresión de las consultas de bancos mediante Swagger.
- Pruebas manuales de integridad en Supabase sin errores reportados y comprobación de que no quedaron registros de prueba.

El asistente revisó los archivos y el historial de Git. La revisión local no incluyó consultas a Supabase, ejecución de migraciones ni repetición de las pruebas manuales.

## Metodología de desarrollo guiado

El desarrollador escribe el código y ejecuta las operaciones de base de datos. El asistente revisa, explica y documenta los avances. Al aprobarse cada bloque, el asistente prepara el commit por responsabilidad, hace push y verifica la sincronización con GitHub según [AGENTS.md](AGENTS.md).

## Pendientes

La siguiente actividad propuesta es definir el esquema de respuesta de tarjetas y los casos de prueba de la API de lectura, previa aprobación. Quedan pendientes los endpoints de tarjetas, las pruebas automatizadas y la configuración definitiva de roles de mínimo privilegio.

El [roadmap](docs/08-roadmap.md) mantiene las etapas de versionado de condiciones financieras, fuentes, ETL, comparación, recomendación, simulación, frontend, CI/CD, despliegue, IA y Cloud Analytics.
