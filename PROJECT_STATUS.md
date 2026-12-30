# Estado de Osakard Finance

La API integrada en `develop` permite listar bancos y tarjetas activos, consultar el detalle por ID y filtrar las tarjetas por banco.

## B7 · Roles de PostgreSQL

La [decisión de lanzamiento v0.1.0](docs/14-release-readiness.md) separa la demo ficticia del catálogo real. El ensayo de PostgreSQL 17.12 preservó datos previos y TEMPORARY de PUBLIC durante la actualización desde `4cc94c6387c0` hasta `78a24bc35ef1`. La restauración ficticia y las pruebas locales de privacidad y carga pasaron. Siguen pendientes las sesiones con diez personas, HTTPS público, recuperación real y la aprobación de las fichas.

La revisión Alembic `78a24bc35ef1` registra la ausencia confirmada de exoneración por comisión. Una base positiva sin reglas ni confirmación conserva su importe documental, pero el cargo aplicable y el beneficio neto quedan indeterminados. El ranking excluye la estimación incompleta. Las filas previas parten sin confirmación. Revertir conserva los datos históricos de comisiones y reglas y pierde las confirmaciones nuevas.

En PostgreSQL 16.16 desechable se comprobó el bloqueo entre dos conexiones en ambos órdenes. Solo persistió la primera operación. La API leyó el indicador de la publicación visible y el ETL importó con el valor predeterminado. Ambos roles recibieron denegaciones al intentar confirmarlo. La discrepancia entre lecturas del BIP-4221 de Interbank queda pendiente de comparar los PDF por hash. Las 25 tarjetas siguen pendientes de validación.

Desde el merge `c678ea5` del PR #13, el bloque de permisos define dos logins de ejecución en un script de administración separado de Alembic. En PostgreSQL 16.16 desechable, el propietario aplicó las migraciones y preparó datos ficticios. FastAPI y el ETL usaron conexiones autenticadas con sus respectivos logins. Las credenciales aleatorias duran un ensayo.

| Rol | Operaciones observadas |
|---|---|
| `osakard_api` | Catálogo y evidencia vigentes visibles. Versiones pendientes y vencidas ocultas en SQL y HTTP. Escrituras, notas internas e historial operativo denegados. |
| `osakard_etl` | Creación de tarjeta inactiva, versión pendiente, membresía, exoneración, ejecución e incidencia. Reentrega idempotente y deduplicación verificadas. Aprobación, publicación y modificación de costos publicados denegadas. |
| Ambos | RLS activo, autenticación incorrecta rechazada, DDL y elevación denegados. El ETL obtuvo claves por IDENTITY y ambos carecieron de privilegios directos sobre las secuencias. |

Para reproducir desde la raíz con Docker local y el entorno Python del backend, ejecutar `python -m scripts.verify_database_roles`. El script usa un contenedor nuevo, almacenamiento temporal y un puerto loopback asignado por Docker. Backend CI incorpora el mismo ensayo. Las 332 pruebas del backend y `pip check` también pasaron localmente.

El [SQL de permisos](infrastructure/postgresql/runtime_roles.sql) presupone una base dedicada con el esquema migrado y roles nuevos. Revoca a PUBLIC la creación de tablas temporales en esa base. El permiso de bloqueo sobre bancos, tarjetas y versiones tiene una política que impide cambiar la fila. El ETL puede actualizar metadatos de ejecuciones para registrar el resultado y la identidad de reentregas. La aplicación en el destino, la provisión de credenciales y la validación de los permisos heredados del proveedor requieren una etapa autorizada.

## B7 · CI del frontend

El PR #12 integró B6 en `develop` mediante `2af9bd5`. El PR #13 añade un workflow independiente para el frontend. En Ubuntu 24.04 pasaron `npm ci`, la compilación de producción y ocho pruebas Playwright con Chromium headless 161.0.8219.4. Se ejecutaron los cuatro recorridos en escritorio y en un viewport móvil emulado con la API de demostración y SQLite temporal. La ejecución local en Windows usa Edge. [Log del primer ensayo del PR](https://github.com/lRen1505/osakard-finance/actions/runs/52243316064)

## B6 · Frontend del MVP

El PR #11 se integró en `develop` mediante `e6d7478`. B6 incorpora React, Vite y Tailwind con catálogo paginado, detalle y fuentes, comparación de dos o tres publicaciones, perfil temporal, recomendaciones explicadas y simulación anual en PEN. Las pantallas utilizan los contratos existentes de FastAPI. Las 25 tarjetas reales continúan pendientes de validación.

La compilación de producción pasó. Se ejecutaron seis pruebas Playwright con Edge en Windows, tres recorridos en 1366 × 900 y los mismos tres en 390 × 844. Las pruebas financieras consultaron FastAPI con siete tarjetas ficticias y SQLite temporal. La prueba de recuperación simuló carga, error y lista vacía. También pasaron las 332 pruebas del backend y `pip check`. La validación móvil utilizó un viewport emulado. [Prueba personal en Windows](frontend/README.md)

## Integración local del ETL antes de B6

El [PR #10](https://github.com/lRen1505/osakard-finance/pull/10) integró B5 mediante `d6c796a`. El desarrollador informó que validó el laboratorio MiniStack persistente. El asistente verificó por SHA-256 las ocho fuentes copiadas, incluido el lockfile, y ejecutó `terraform fmt -check`. La copia conserva el manejador de diagnóstico. El [nuevo adaptador](docs/12-cloud-etl.md) se empaqueta aparte y solo acepta el banco ficticio del laboratorio.

Pasaron 324 pruebas y `pip check`. Los cinco casos nuevos de integración se repitieron en PostgreSQL 16 local con rollback y las 13 tablas de negocio quedaron vacías. Se simularon los eventos y la lectura del objeto. La firma se verificó sin enviar solicitudes. El desarrollador desplegó el ZIP y confirmó la activación de Lambda. La importación falló por incompatibilidad entre Python 3.13 sobre Alpine y las extensiones para Python 3.11 con glibc.

En el PR #11 pasaron 332 pruebas y pip check. El asistente comprobó el hash del ZIP instalado, su importación en Python 3.11.18 con glibc 2.26, el socket en un contenedor desechable, salud HTTP y negociación PostgreSQL desde Docker.

El desarrollador validó el recorrido S3 → SQS → Lambda → PostgreSQL en MiniStack 1.6.2 con el ejecutor Docker estricto. La ejecución 43 insertó la tarjeta ficticia y la 44 reconoció el mismo contenido bajo otra clave. La reentrega de esa clave con el mismo ETag volvió a invocar Lambda y conservó ambas ejecuciones y una única versión pendiente. Tras el reinicio ordenado se recuperaron el inventario y el ZIP. Las 25 tarjetas reales siguen pendientes de validación. [Resultados del ensayo local](docs/13-ministack-runtime.md#resultado-del-ensayo-local)

## B5 · Recomendaciones

El [PR #9](https://github.com/lRen1505/osakard-finance/pull/9) integró B4 en `develop` mediante `fe0308e`. En `feature/recommendation-engine` se implementó el [motor de recomendaciones](docs/11-recommendations.md) con perfil temporal, comprobaciones de compatibilidad, simulación compartida con B4, clasificación y abstención. Las observaciones de B2 siguen pendientes de revisión. No se activaron productos ni se garantizan aprobaciones.

Pasaron 299 pruebas con advertencias como errores y `pip check`. Los 33 casos nuevos incluyen 22 unitarios y 11 de integración. El asistente repitió los 11 de integración en PostgreSQL 16 aislado con reversión y verificó las 13 tablas de negocio vacías. No se requirieron migraciones ni cambios de infraestructura.

## B4 · Simulación anual

El [PR #8](https://github.com/lRen1505/osakard-finance/pull/8) integró B3 en `develop` mediante `3416eda`. En `feature/financial-simulator` se implementó la [simulación anual](docs/10-annual-simulation.md) con perfil temporal, validación de categorías, límites, exoneraciones y revisión independiente de costos y cashback. La captura de B2 sigue pendiente de revisión financiera.

Pasaron 266 pruebas con advertencias como errores, incluidas 38 unitarias y 17 de integración nuevas, y `pip check`. El asistente repitió las 17 de integración en PostgreSQL 16 aislado y comprobó que las 13 tablas de negocio quedaron vacías. La revisión `f832ad1c2470` pasó avance, reversión y reaplicación local sin diferencias con el ORM. Se mantuvieron RLS y las restricciones de tabla para los roles simulados. Sin cambios en Supabase ni MiniStack.

## B3 · Catálogo y comparación

El [PR #7](https://github.com/lRen1505/osakard-finance/pull/7) integró B2 en `develop` mediante `0c7561f`. En `feature/card-comparison` se implementaron las consultas de catálogo y detalle financiero y la comparación de dos o tres publicaciones visibles. Las 25 observaciones de B2 siguen pendientes de revisión. B3 no activa tarjetas ni aprueba versiones.

El asistente verificó 211 pruebas con advertencias como errores y `pip check`. Los 49 casos nuevos incluyen 16 unitarios y 33 de integración. Los 33 de integración se repitieron en PostgreSQL 16 local con datos ficticios y rollback, y las 13 tablas de negocio quedaron vacías. No hubo migraciones ni cambios de infraestructura. La interfaz de usuario corresponde a B6.

## B2 · Recopilación y ETL

El [PR #6](https://github.com/lRen1505/osakard-finance/pull/6) integró B1 en `develop` mediante `3302a9f`. Sobre ese merge se implementó el [ETL de B2](docs/09-banking-etl.md). La captura manual contiene 25 tarjetas de cinco bancos, 25 membresías y 16 umbrales de consumo. La validación del lote no encontró duplicados ni rechazos. Las condiciones quedan pendientes de revisión documental y no se publicaron en la API de producción.

Pasaron 162 pruebas con advertencias como errores y `pip check`. Los siete casos de integración de B2 también pasaron en PostgreSQL 16.16 local con reversión por prueba. Se verificó que las 13 tablas de negocio quedaron vacías. No se instaló infraestructura ni se escribió en Supabase.

## B1 · Modelo financiero

El [PR #5](https://github.com/lRen1505/osakard-finance/pull/5) se integró en `develop` mediante `ddbe5e2`. Sobre esa base, `feature/financial-product-model` añade ocho tablas y dos consultas públicas para condiciones vigentes y categorías activas. La consulta de fuentes incluye evidencia secundaria solo mientras respalde una publicación visible.

Antes de revisar una versión pendiente, `FinancialProductService.record_conditions` guarda sus condiciones una sola vez dentro de un punto de restauración. El llamador controla la transacción exterior. Las correcciones requieren otra versión. `DataQualityIssueService` registra, lista y resuelve incidencias internas por ejecución.

El asistente verificó 141 pruebas con `-W error` y `pip check`. En PostgreSQL 16.16 local aislado, con esquema inicialmente vacío, ejecutó avance, reversión a base y avance a `c8a4913fe620`. Alembic no detectó diferencias. Se repitieron 47 casos financieros con sesiones transaccionales locales tras sustituir nueve comparaciones de mensajes específicos de SQLite por códigos SQLSTATE o nombres de restricciones. Dos publicaciones simultáneas dejaron solo la versión mayor publicada. Las 13 tablas de negocio quedaron vacías.

Las 14 tablas tenían RLS activo y ninguna política. Los roles simulados `anon`, `authenticated` y un lector sin privilegios carecían de acceso a esas tablas y 12 secuencias. Incluso con permisos transitorios en `alembic_version`, RLS ocultó la fila y rechazó insertar otra. Los permisos transitorios se revirtieron. Ensayo puntual fuera de CI con administrador local para las migraciones y pruebas funcionales. No acredita permisos de producción ni constituye una prueba de carga. No se migró Supabase.

## Versionado financiero

En `feature/financial-data-versioning` se implementaron las tres tablas de procedencia y versiones del [diccionario](docs/07-modelo-de-datos.md), con modelos, esquemas, repositorios, servicios y dos consultas públicas. El catálogo existente sigue disponible aunque todavía no haya versiones publicadas.

Los servicios internos comparten la sesión de la operación. El llamador abre la transacción y decide el commit o rollback. `DataSourceService.record` registra cada captura independiente. Usar únicamente URLs oficiales públicas sin secretos. `EtlRunService.start` y `finish` registran estados y contadores. `CardVersionService.create_pending` requiere una fuente y admite captura manual sin ejecución ETL. Tras verificar los datos, `review` registra la decisión y `publish` reemplaza la publicación previa sin eliminarla. El pipeline de extracción y la validación de condiciones financieras completas quedan pendientes.

El asistente ejecutó 27 pruebas unitarias y 86 de integración, y repitió la suite completa con `-W error` (113/113). Pasó `pip check`. Se probaron restricciones, visibilidad, fechas, trazabilidad y rollback tras un fallo simulado al publicar. Se generó SQL PostgreSQL de avance y reversión sin conexión. No se aplicó la revisión en Supabase.

## Integración de CreditCard en develop

El [PR #3](https://github.com/lRen1505/osakard-finance/pull/3) incorporó 53 commits de `feature/credit-card-model` mediante el [merge 904b7f0](https://github.com/lRen1505/osakard-finance/commit/904b7f0f82cb6fcd12e0bc424f56b026164d7751). El árbol resultante coincidió con el de `3fdd54a`. Tras sincronizar `develop` por fast-forward, el asistente verificó 61/61 pruebas locales con `-W error`, `pip check` y `git diff --check`. [Backend CI](https://github.com/lRen1505/osakard-finance/actions/runs/49717960548) terminó en Success en 38 segundos y publicó un artifact. `main` permaneció en `aa6fd2b`.

El [Ruleset activo](https://github.com/lRen1505/osakard-finance/rules/29635945) restringe eliminaciones y bloquea los pushes forzados en `main` y `develop`. Exige un PR actualizado con la base y el control `Backend Tests` de GitHub Actions. El mínimo de aprobaciones configurado es cero.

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

- `GET /api/v1/credit-cards/` devuelve una lista de `CreditCardResponse`. El filtro `bank_id` es opcional y, si se envía, debe ser un entero positivo (`Query(default=None, gt=0, le=MAX_BIGINT)`).
- `GET /api/v1/credit-cards/{card_id}` requiere un entero positivo (`Path(..., gt=0, le=MAX_BIGINT)`) y devuelve una tarjeta o un 404 con `{"detail":"Credit card not found"}`. Ambos detalles documentan el 404 con ErrorResponse y un ejemplo.

### Validación de identificadores de bancos y tarjetas

El detalle de bancos ahora exige un entero positivo mediante `Path(..., gt=0, le=MAX_BIGINT)`. Antes, cero y los enteros negativos llegaban al servicio. Ahora FastAPI los rechaza con 422, igual que en tarjetas. Un identificador positivo inexistente sigue produciendo 404.

### Pruebas aisladas ejecutadas por el asistente

La primera importación falló con `KeyError: 'DB_USER'` porque la simulación de `os.getenv` dejaba fuera los accesos directos a `os.environ`. Se sustituyó temporalmente el entorno antes de importar la aplicación, se bloqueó la carga de `.env` y se usó SQLite en memoria con datos ficticios y una sustitución de `get_db` en FastAPI. Las solicitudes se ejecutaron en modo de solo lectura.

- Compilaron los 22 archivos de `backend/app`, la importación funcionó y `pip check` terminó sin dependencias rotas.
- Banks (6/6): listado y detalle de 1 con 200, detalle de 99999 con 404 y valores 0, -5 y ABC con 422.
- CreditCard (14/14): cuatro listados con y sin filtro, cuatro consultas de detalle con tarjetas visibles, ocultas o inexistentes y seis solicitudes con parámetros inválidos.
- Salud devolvió 200. OpenAPI mostró `exclusiveMinimum: 0` en ambos detalles y el filtro por banco, además de la descripción `Unique identifier of the bank`. No hubo advertencias de Starlette.
- Tras el rollback se verificaron cero filas en ambas tablas, el entorno restaurado y cero dependencias sobrescritas. Esta ejecución aislada no evaluó PostgreSQL, RLS ni los permisos de Supabase.

## Verificaciones manuales del desarrollador

Tras incorporar `gt=0`, el desarrollador confirmó 10/10 casos de validación. El listado sin filtro y los filtros por banco existente e inexistente devolvieron 200. Una tarjeta inexistente con ID positivo devolvió 404. Los valores `0`, `-5` y `ABC` devolvieron 422 para cada uno de los dos parámetros.

El desarrollador repitió los ocho casos HTTP descritos a continuación con resultado satisfactorio (8/8). Confirmó el rollback y la ausencia de advertencias de Starlette.

El 13 de diciembre, el desarrollador confirmó la compilación e importación del router y el registro de ambas rutas en Swagger. Obtuvo HTTP 200 para el listado vacío y los filtros por banco existente e inexistente, 404 para una tarjeta inexistente y 422 para el parámetro inválido `ABC`.

El desarrollador ejecutó manualmente ocho casos de integración con TestClient y registros temporales. Pasaron el listado de tarjetas activas, la exclusión de tarjetas inactivas, la exclusión de bancos inactivos, el filtro por banco, la consulta por ID, la serialización JSON, la consulta de tarjetas ocultas por ID y la limpieza de datos. La ejecución terminó con `Rollback completed` y `All HTTP integration tests passed`.

El desarrollador confirmó la compilación e importación de `CreditCardService`. Pasaron los seis casos manuales del servicio: listado, exclusión de tarjetas inactivas, filtro por banco, consulta por ID, tarjeta oculta por ID y tarjeta inexistente. La ejecución terminó con `Rollback completed` y `All service tests passed`.

El 12 de diciembre, el desarrollador reportó que el repositorio superó las comprobaciones de compilación, importación y consultas sin registros. También pasaron seis casos manuales contra PostgreSQL: listado de tarjetas activas, exclusión de tarjetas inactivas, exclusión de bancos inactivos, filtro por banco, consulta por ID y exclusión de tarjetas ocultas por ID. La ejecución terminó con `Rollback completed` y `All repository tests passed`.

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

## Infraestructura de pytest

El [pytest.ini](pytest.ini) de la raíz define el descubrimiento en `backend/tests`, añade la raíz a la ruta de importación y registra los marcadores `unit` e `integration` con validación estricta. Ejecutar desde la raíz en un proceso nuevo. La opción `--ignore` excluye `backend/test_connection.py` de la búsqueda recursiva. Invocar ese archivo directamente queda fuera del aislamiento de la suite.

Antes de la colección, [conftest.py](backend/tests/conftest.py) detecta la importación anticipada del módulo de base de datos, establece variables ficticias, desactiva `load_dotenv` y bloquea psycopg y conexiones externas mediante sockets de Python. Admite conexiones de bucle local para el funcionamiento de Windows. La importación protegida vincula la aplicación a SQLite en memoria.

| Fixture | Alcance | Responsabilidad |
|---|---|---|
| `test_engine` | Sesión | Crea las 13 tablas del modelo en SQLite con claves foráneas activas. El motor usa StaticPool y se libera al terminar pytest. |
| `db_session` | Función | Abre una transacción externa con puntos de guardado, cierra la sesión y revierte los datos incluso si la sesión hizo commit. |
| `client` | Función | Sustituye `get_db` por la sesión de prueba, cierra TestClient y restaura los overrides previos. |

Usar solicitudes secuenciales y preparar datos con identificadores explícitos. SQLite no reproduce la generación de BIGINT IDENTITY, las secuencias, RLS ni los permisos de PostgreSQL. La creación de tablas mediante metadatos tampoco verifica las migraciones de Alembic.

El asistente ejecutó seis comprobaciones temporales con pytest 9.2.0 y advertencias tratadas como errores. Pasaron los bloqueos, la creación de tablas, las consultas HTTP con datos ficticios y salud (200), la limpieza entre casos, el rechazo de una clave foránea inválida y la recuperación posterior. Se verificaron la restauración del entorno y los overrides, la liberación del motor y la detección de importaciones anticipadas. La colección desde la raíz y la búsqueda ampliada a `backend` excluyeron el diagnóstico de conexión. `pip check` pasó. Se eliminó el archivo temporal.

### Pruebas persistentes de salud

El desarrollador implementó [dos pruebas de integración](backend/tests/integration/test_health.py) y reportó 2 aprobadas en 0,12 s. Cada caso recibe su propio `client` y consulta `GET /api/v1/health`. Uno verifica HTTP 200 y el otro compara el JSON completo con `{"status":"ok","service":"osakard-finance-api"}`. El endpoint comprueba que la API responde. No consulta la base de datos ni comprueba la disponibilidad de Supabase.

El asistente confirmó que ambas pruebas pasaron por archivo con `-W error` (0,14 s), por marcador `integration` (0,11 s) y en la suite completa (0,13 s). Las tres ejecuciones usaron las fixtures aisladas y solo recopilaron esos dos casos. `backend/test_connection.py` quedó excluido. También pasaron `pip check` y `git diff --check`.

### Avance de la suite persistente

Cada bloque se valida por archivo, por marcadores y con la suite completa en procesos separados con `-W error`, además de `pip check` y `git diff --check`. Los tiempos corresponden a la ejecución completa de pytest en cada cierre. Los casos planificados miden avance funcional, no cobertura de código.

| Bloque | Casos del bloque | Unitarias | Integración | Total | Tiempo |
|---|---:|---:|---:|---:|---:|
| BankService | 4 | 4 | 2 | 6 | 0,14 s |
| CreditCardService | 5 | 9 | 2 | 11 | 0,17 s |
| Banks HTTP | 8 | 9 | 10 | 19 | 0,33 s |
| CreditCard HTTP | 16 | 9 | 26 | 35 | 0,47 s |
| Seguridad y aislamiento | 10 | 9 | 36 | 45 | 0,53 s |

El desarrollador implementó las cuatro pruebas de BankService. El asistente verificó la delegación al repositorio simulado para el listado con y sin resultados y la búsqueda por ID existente e inexistente.

Las cinco pruebas de CreditCardService verifican el listado general, el filtro por banco, la lista vacía y el detalle existente o ausente. El repositorio simulado con `autospec` permite comprobar los argumentos y el número de llamadas sin consultar SQLite.

Banks cubre los seis casos previstos y dos adicionales (catálogo vacío y banco inactivo por ID). Las pruebas comprueban el orden, la visibilidad, el JSON y la ubicación de los errores 422.

CreditCard verifica el orden por nombre e ID, el JSON con campos completos y nulos, los filtros por banco, los registros ocultos y los errores 404 y 422. El catálogo vacío y un segundo banco activo amplían los 14 escenarios previstos. Se han completado 31/31 casos funcionales y cuatro adicionales.

Los 10 casos de infraestructura forman parte de las 36 pruebas de integración. Verifican el motor y la sesión aislados, el bloqueo de dotenv y de tres entradas de psycopg, la exclusión de `test_connection.py`, el rollback tras flush y commit, la restauración de un override previo y el rechazo de tarjetas sin banco. El asistente verificó los 45 casos también en orden inverso (0,50 s). Los cinco bloques pasaron con advertencias tratadas como errores, dependencias consistentes y sin errores de espacios en los cambios preparados.

## Revisión previa al Pull Request

**H-01.** Ambos detalles y el filtro de tarjetas aceptan enteros de 1 a 9223372036854775807. El máximo pasa la validación y el siguiente entero produce 422. El asistente comprobó OpenAPI y las 51 pruebas con advertencias como errores. En ese bloque el diff acumulado aún contenía espacios previos en la revisión 4cc94c6387c0.

**M-04, B-01 a B-03.** Banks desempata por `bank_id` y devuelve `list[Bank]` o `Bank | None` en ambas capas. Pasaron 52 pruebas, incluido el empate. Se alinearon los parámetros y se retiraron cuatro espacios de la línea 38 de la migración, sin cambiar SQL. El diff acumulado quedó limpio.

**B-04.** Para respuestas nuevas se recomienda `str | None` si la clave debe estar presente aunque admita `null`. Reservar `= None` para claves que puedan omitirse al validar. Se mantienen los campos omitibles de BankResponse y los anulables obligatorios de CreditCardResponse.

**M-03 y B-05.** Los seis casos de OpenAPI verifican límites, esquemas de éxito y error, ejemplos frente a TestClient y el contrato de salud. Pasaron 58 pruebas. Se mantienen las rutas y el 422 de FastAPI.

**M-06.** El asistente comparó el contenido decodificado de requirements con la versión UTF-16 y comprobó con pip las 38 versiones instaladas. Pasaron las 58 pruebas y `pip check`. Backend CI #1 confirmó la instalación limpia en Ubuntu. Los prerrequisitos de M-02 se detallan en README.

**M-07 (SQLite).** Se rechazan slugs repetidos dentro del banco y la reasignación a un banco inexistente. Dos bancos pueden compartir slug de tarjeta. La primera comprobación de limpieza abrió una transacción antes del rollback. Al separar las fixtures se verificaron ambas tablas vacías antes y después de cada caso. El asistente confirmó 9 pruebas unitarias y 52 de integración (61 en total) con `-W error`, `pip check` y ambos controles de espacios. SQLite no certifica el comportamiento de PostgreSQL.

## Integración continua del backend

El [workflow Backend CI](.github/workflows/backend-ci.yml) se activa con cada push a `main`, `develop` o `feature/**` y en pull requests dirigidos a `main` o `develop`. El único job, `Backend Tests`, tiene un límite de 10 minutos. Configura Python 3.11 y la caché de pip en Ubuntu 24.04, instala las dependencias y ejecuta `pip check`. Después ejecuta pytest por marcador y la suite completa con `-W error`.

El token solo concede `contents: read` y checkout no conserva credenciales. Las pruebas usan el aislamiento de pytest descrito arriba, sin secretos de producción ni acceso a Supabase. El workflow no despliega la aplicación.

### Primera ejecución

El asistente confirmó en GitHub que el push de `61c7f32` a `feature/credit-card-model` activó [Backend CI #1 (49219097712)](https://github.com/lRen1505/osakard-finance/actions/runs/49219097712). La ejecución terminó en **Success** en 49 segundos. El job duró 45 segundos y se publicó el artifact `backend-test-results`.

El desarrollador revisó los logs y confirmó la instalación en Ubuntu 24.04 con Python 3.11, el éxito de `pip check` y los resultados de pytest. Pasaron 9/9 pruebas unitarias, 52/52 de integración y 61/61 al repetir la suite completa. Estas cifras cuentan casos y no miden cobertura de código.

La suite completa genera `test-results/pytest-results.xml` en formato JUnit. La carga del artifact se intenta incluso tras fallos y la retención configurada es de siete días.

### Simulación controlada y recuperación

Tras el éxito de [Backend CI #2](https://github.com/lRen1505/osakard-finance/actions/runs/49467235757), el asistente creó `feature/ci-failure-demo` desde `37e7edd` para verificar que un fallo unitario marque el job como fallido y permita completar el diagnóstico. Solo se añadió y retiró `backend/tests/unit/test_ci_failure_demo.py`. Se conserva la rama como evidencia.

| Commit temporal | pytest local con `-W error` | Ejecución remota | Artifact |
|---|---|---|---|
| `7fd3363` | Unitarias 9 aprobadas y 1 fallida, integración 52 aprobadas, suite 61 aprobadas y 1 fallida | [#3 · 49479199236](https://github.com/lRen1505/osakard-finance/actions/runs/49479199236) · Failure, 33 s | `backend-test-results` (16851525206), 1,44 KB |
| `41663ca` | Unitarias 9/9, integración 52/52, suite 61/61 | [#4 · 49479929848](https://github.com/lRen1505/osakard-finance/actions/runs/49479929848) · Success, 34 s | `backend-test-results` (16850401935), 1,25 KB |

En local solo falló la aserción intencional de `test_ci_failure_demo` en la línea 6. En el [job #3](https://github.com/lRen1505/osakard-finance/actions/runs/49479199236/job/152318214112), GitHub registró código 1 en unitarias y suite completa. Integración y la carga del reporte finalizaron con éxito. El pipeline conservó el estado fallido y publicó evidencia. En el [job #4](https://github.com/lRen1505/osakard-finance/actions/runs/49479929848/job/152320638094) pasaron los tres pasos de pruebas y la publicación. El árbol restaurado coincidió con el de `37e7edd` antes del cierre documental.

La publicación del archivo configurado como única entrada del artifact respalda la generación del JUnit. La API denegó la descarga del ZIP de #3 (401) y de los logs (403). Quedan sin verificar el contenido XML, los recuentos remotos exactos y el mensaje de la aserción en el runner.

### Seguridad y concurrencia de Backend CI

- [3847cfe · CI correcta](https://github.com/lRen1505/osakard-finance/actions/runs/49484736696). Se verificaron los SHA completos contra las etiquetas oficiales de checkout v7.0.1, setup-python v7.1.0 y upload-artifact v7.0.2. Se mantienen `contents: read` y `persist-credentials: false`.
- [8f0bb90 · CI correcta](https://github.com/lRen1505/osakard-finance/actions/runs/49484945117). La concurrencia agrupa por `github.workflow` y `github.ref`. Un push y un PR tienen referencias distintas. Se comprobó la separación mediante ejemplos locales, sin provocar cancelaciones en GitHub.
- [3cd59e1 · CI correcta](https://github.com/lRen1505/osakard-finance/actions/runs/49485105230). Se validó localmente la configuración semanal de [Dependabot](.github/dependabot.yml) para `github-actions` en la raíz. Queda pendiente comprobar la primera revisión cuando el archivo llegue a `main`. Revisar los cambios de SHA y las notas de versión antes de aceptar actualizaciones.

## Pendientes

Antes de un despliegue público, separar roles y verificar privilegios mínimos, permisos efectivos y RLS (M-01). Automatizar el ensayo de PostgreSQL aislado.

Quedan para etapas autorizadas la refactorización de las conexiones y del aislamiento (M-05) y la medición de cobertura. Cada merge requiere aprobación expresa.

El [roadmap](docs/08-roadmap.md) mantiene las etapas de versionado de condiciones financieras, fuentes, ETL, comparación, recomendación, simulación, frontend, CI/CD, despliegue, IA y Cloud Analytics.

## Cierre B7 para revisión

PR #16 integrado en develop (f114757). Comprobados en PostgreSQL 17 ficticio los permisos restringidos de service_role y el funcionamiento de la API y del ETL. El entrypoint de demo, readiness y CORS se probaron localmente. Pasaron 353 pruebas Python y ocho recorridos de navegador, además de la compilación. Las 25 fichas siguen pendientes. [Controles, alternativas de respaldo y preparación de alojamiento](docs/15-launch-controls.md).
