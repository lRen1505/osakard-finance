# Estado de Osakard Finance

Revisión local del 2 de diciembre de 2026. El catálogo de bancos tiene una implementación de lectura integrada en `develop`. El catálogo de tarjetas cuenta con diseño de datos y está pendiente de implementación.

## Metodología aprobada el 11 de diciembre de 2026

El desarrollador escribirá el código de aplicación y ejecutará los comandos importantes. El asistente revisará los cambios, explicará los errores, propondrá pruebas y mantendrá al día los documentos afectados al cerrar cada etapa. Las reglas completas se recogen en [AGENTS.md](AGENTS.md).

Al iniciar esta revisión, Git mostraba un árbol de trabajo limpio en `feature/credit-card-model`. La implementación de `CreditCard` queda pendiente de las siguientes instrucciones del desarrollador.

## Base comprobada en la revisión del 2 de diciembre

| Área | Evidencia local |
|---|---|
| Planificación | Los ocho documentos de `docs/` cubren problemática, competidores, propuesta de valor, requerimientos, MVP, arquitectura, modelo de datos y roadmap. |
| Git | `feature/credit-card-model` y `develop` apuntan a `a699118`, integración del PR #2 de `feature/project-setup`. Sus referencias locales de seguimiento coinciden. `main` apunta a `aa6fd2b`. El árbol estaba limpio antes de crear estos documentos. |
| Backend | Existe `.venv/`. Las dependencias se declaran en `backend/requirements.txt`. FastAPI registra la raíz, salud y el router de bancos en `backend/app/main.py`. |
| Persistencia | El modelo `Bank` usa una identidad BIGINT y un slug único. La revisión inicial `e8e6c20ff33a` define la tabla `banks`. Alembic usa `Base.metadata` e importa el modelo de bancos. |
| Datos iniciales | El seed incluye BCP, Interbank, BBVA, Scotiabank y Banco Falabella. Omite conflictos por slug y cuenta los identificadores devueltos por PostgreSQL. |
| API | `GET /api/v1/banks/` lista bancos activos ordenados por nombre. `GET /api/v1/banks/{bank_id}` devuelve 404 si el banco está inactivo o ausente. El recorrido pasa por router, servicio y repositorio, con `BankResponse` como esquema de salida. |

## Alcance de la verificación

Se inspeccionaron archivos de diseño, código y metadatos locales de Git. El desarrollador reporta haber conectado Supabase, aplicado la migración, cargado el seed y probado las consultas con Swagger. Esta revisión acredita los artefactos que lo permiten. La conectividad, la revisión aplicada, las filas actuales y las respuestas HTTP no se verificaron en ejecución. No se ejecutaron pruebas, migraciones ni seeds.

El roadmap refleja la configuración del backend y los endpoints de bancos. La casilla de PostgreSQL y Supabase corresponde a la configuración de conexión del proyecto. La configuración de la base cloud para despliegue y la validación de sus permisos siguen pendientes de verificación.

Las pruebas manuales de los endpoints en Swagger fueron reportadas por el desarrollador. Las pruebas automatizadas de los endpoints y su integración en CI siguen pendientes. El repositorio declara `pytest` e incluye `backend/test_connection.py`, una comprobación de conectividad mediante `SELECT 1`.

Las carpetas locales `frontend/`, `pipelines/`, `analytics/`, `infraestructure/` y `.github/` carecen de archivos versionados.

## Próxima etapa propuesta

1. Tras aprobación, implementar únicamente el modelo SQLAlchemy `CreditCard` y la relación de un banco con muchas tarjetas. Seguir la sección 6.2 de [Modelo de datos](docs/07-modelo-de-datos.md) para tipos, longitudes y nulabilidad.
2. Vincular `bank_id` a `banks.bank_id` y definir `UNIQUE (bank_id, slug)`. Así dos bancos pueden usar el mismo slug mientras cada banco identifica sus productos sin duplicados. Mantener red, segmento y enlaces en el producto, y reservar tasas, comisiones y beneficios para las versiones.
3. Registrar el modelo en los metadatos que usa Alembic y verificar localmente el mapeo, la clave foránea y la restricción compuesta sin acceder a Supabase ni cargar secretos. Presentar el cambio para revisión.
4. En una etapa posterior, preparar y revisar la migración sucesora de `e8e6c20ff33a`. Su ejecución requiere autorización explícita.

Después quedan la API de tarjetas, el versionado de condiciones, tasas, comisiones, beneficios y requisitos con sus fuentes, el pipeline ETL y sus controles de calidad. El MVP también contempla comparación, recomendación explicable, simulación y frontend React/Vite. Siguen pendientes las pruebas automatizadas, CI/CD con GitHub Actions y despliegue gratuito. IA y Cloud Analytics corresponden a fases posteriores del [roadmap](docs/08-roadmap.md).
