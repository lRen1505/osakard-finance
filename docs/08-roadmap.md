
# 08. Roadmap y planificación del proyecto

| Información | Detalle |
|---|---|
| Proyecto | Osakard Finance |
| Fase | Investigación y planificación |
| Versión | 1.0 |
| Fecha | 30/11/2026 |
| Estado | Planificación inicial |
| Metodología | Desarrollo ágil incremental |
| Presupuesto objetivo | S/ 0 |

## 1. Introducción

El presente documento establece la planificación,
organización y evolución del desarrollo de
Osakard Finance.

El proyecto se ejecutará mediante entregas
incrementales, priorizando la construcción
de un Producto Mínimo Viable funcional antes
de incorporar capacidades avanzadas.

La planificación permitirá controlar el alcance,
gestionar tareas, identificar dependencias
y evaluar el progreso del proyecto.

## 2. Objetivos de planificación

- Organizar el desarrollo mediante fases.
- Priorizar las funcionalidades del MVP.
- Establecer entregables verificables.
- Gestionar los riesgos del proyecto.
- Controlar el alcance y los recursos.
- Mantener un historial de desarrollo.
- Facilitar la mejora continua.
- Construir un portafolio profesional.

## 3. Metodología de trabajo

Osakard Finance utilizará un enfoque de
desarrollo ágil e incremental, incorporando
prácticas de Scrum y Kanban adaptadas a
un proyecto individual.

Las fases originales se conservan como referencia. El MVP se ejecuta en siete bloques, con una rama desde `develop` y un PR por bloque. Una autorización cubre implementación, pruebas, correcciones, documentación y publicación del PR. Cada bloque debe pasar CI. El desarrollador autoriza por separado el merge, las migraciones remotas, las escrituras reales y otras operaciones críticas.

| Bloque | Criterio de aceptación | Jornadas estimadas |
|---|---|---|
| B1 Modelo financiero | Condiciones por versión, categorías, fuentes e incidencias con relaciones y restricciones probadas. | 2–3 |
| B2 Datos y ETL | Catálogo trazable de cinco bancos, meta de 25 tarjetas verificables, carga reproducible, validación y administración restringida. | 4–7 |
| B3 Catálogo y comparación | Buscar, filtrar y comparar hasta tres tarjetas vigentes, indicando datos desconocidos. | 2–3 |
| B4 Motor financiero | Simular el resultado anual para pago total y validar todos los casos financieros aprobados. | 2–4 |
| B5 Recomendación | Hasta tres alternativas explicables con perfil temporal y abstención ante datos insuficientes. | 2–3 |
| B6 Frontend | Recorrido responsive y accesible de catálogo, comparación, cuestionario, resultados y simulación. | 4–6 |
| B7 Producción | PostgreSQL, RLS, permisos, rendimiento, usabilidad, CI de frontend y despliegue HTTPS gratuito verificados. | 3–5 |

Los sprints semanales permiten revisar el avance sin fragmentar la autorización de un bloque.

Cada sprint contará con:

- Objetivo.
- Tareas priorizadas.
- Entregables.
- Criterios de aceptación.
- Pruebas correspondientes.
- Revisión de resultados.
- Identificación de mejoras.

La metodología podrá adaptarse según la
complejidad de las actividades y la
disponibilidad del desarrollador.

## 4. Herramientas de gestión

| Herramienta | Finalidad |
|---|---|
| GitHub Repository | Control de versiones. |
| GitHub Projects | Gestión visual de actividades. |
| GitHub Issues | Registro de tareas y errores. |
| GitHub Milestones | Seguimiento de entregables. |
| GitHub Pull Requests | Revisión e integración de cambios. |
| GitHub Actions | Automatización de pruebas. |
| Visual Studio Code | Desarrollo y documentación. |
| Markdown | Documentación técnica. |
| Mermaid | Diagramas versionados. |

No será obligatorio contratar herramientas
de gestión de proyectos de pago.

## 5. Roadmap general

### Fase 1. Investigación y planificación

Objetivo:

Definir el problema, alcance, requerimientos
y arquitectura del proyecto.

Actividades:

- [x] Identificación del problema.
- [x] Análisis de competidores.
- [x] Definición de propuesta de valor.
- [x] Especificación de requerimientos.
- [x] Definición del MVP.
- [x] Diseño de arquitectura tecnológica.
- [x] Diseño del modelo de datos.
- [x] Finalización del roadmap.
- [ ] Configuración de GitHub Projects.

Entregables:

- Documentación inicial.
- README profesional.
- Arquitectura propuesta.
- Modelo entidad-relación.
- Plan de implementación.

### Fase 2. Ingeniería de datos

Objetivo:

Construir una base de información bancaria
centralizada, verificable y estructurada.

Actividades:

- [x] Configurar el entorno Python.
- [x] Crear la estructura del repositorio.
- [x] Configurar PostgreSQL y Supabase.
- [ ] Implementar modelos relacionales.
  - [x] Modelar fuentes, ejecuciones ETL y versiones con historial y publicación única. Generar y verificar SQL de Alembic sin conexión.
  - [x] B1. Modelar tasas, comisiones, membresías, exoneraciones, recompensas, categorías, requisitos e incidencias. Verificar el SQL generado para avance y reversión.
  - [x] B1. Probar la carga interna por versión, la gestión de incidencias y las consultas de condiciones, categorías y fuentes.
  - [x] Ensayar las revisiones `b9e240cde817` y `c8a4913fe620`, dos publicaciones concurrentes y los permisos simulados en PostgreSQL 16 aislado.
  - [x] Relacionar `Bank` y `CreditCard` en ambos sentidos y garantizar la unicidad de `(bank_id, slug)`.
  - [x] Centralizar el registro de modelos en Alembic y crear la migración de `credit_cards`.
  - [x] Ejecutar pruebas manuales de integridad en Supabase y comprobar la ausencia de registros de prueba (verificación del desarrollador).
- [x] Configurar SQLAlchemy.
- [x] Configurar Alembic.
- [x] Crear migraciones iniciales.
- [x] Investigar fuentes bancarias de cinco entidades.
- [x] Definir el [formato de recopilación de B2](09-banking-etl.md).
- [x] Recopilar información de 25 tarjetas y sus membresías.
- [x] Implementar normalización y deduplicación.
- [x] Validar datos y registrar incidencias.
- [x] Probar carga transaccional y revisión interna en aislamiento.
- [x] Registrar fuentes, localizadores y fechas de consulta.
- [x] Ejecutar pruebas de calidad de datos y recarga.
- [ ] Contrastar vigencia y condiciones completas antes de publicar. Completar tasas, seguros, requisitos y beneficios para comparar costos.

Entregables:

- Base de datos funcional.
- Catálogo bancario inicial.
- Pipeline ETL.
- Reporte de calidad de datos.
- Scripts de recopilación autorizada.

### Fase 3. Motor de recomendación

Objetivo:

Desarrollar la lógica financiera que permita
evaluar las tarjetas según el perfil del usuario.

Actividades:

- [x] Definir el esquema del perfil financiero temporal.
- [x] Validar intervalos de ingresos y gastos mensuales por categoría.
- [x] Implementar reglas de compatibilidad y abstención.
- [x] Desarrollar el motor financiero de pago total con perfil de gastos mensuales en PEN.
- [x] Calcular cashback verificable por categorías con topes mensuales y anuales.
- [x] Evaluar membresías y exoneraciones computables.
- [x] Identificar costos desconocidos y omitir el resultado neto incompleto.
- [x] Establecer criterios de clasificación y desempate.
- [x] Generar hasta tres recomendaciones explicables con evidencia y advertencias.
- [x] Probar el cálculo anual de B4, incluido CA04.
- [x] Probar las reglas de clasificación de B5.

Entregables:

- Motor financiero.
- Motor de recomendación.
- Reglas de clasificación documentadas.
- Casos de prueba financieros.

### Fase 4. Desarrollo Full Stack

Objetivo:

Construir una aplicación web que permita
interactuar con la información bancaria
y los motores financieros.

Actividades del backend:

- [x] Configurar FastAPI.
- [x] Implementar endpoints bancarios.
- [x] Consultar la versión publicada y su fuente con filtros de visibilidad y vigencia.
- [x] Implementar endpoints de tarjetas.
  - [x] Validar identificadores positivos con `Query` para el filtro opcional `bank_id` y `Path` para `card_id`.
  - [x] Definir el esquema Pydantic `CreditCardResponse` para objetos ORM.
  - [x] Verificar manualmente la serialización JSON y los campos anulables (pruebas del desarrollador).
  - [x] Implementar las consultas de listado y detalle en `CreditCardRepository` con filtro opcional por banco en el listado y control de actividad en ambas consultas.
  - [x] Verificar manualmente las consultas sin registros y seis casos funcionales en PostgreSQL (pruebas del desarrollador).
  - [x] Verificar las consultas del repositorio de tarjetas mediante la integración HTTP con SQLite.
  - [x] Implementar el listado y la consulta por ID en `CreditCardService`.
  - [x] Verificar manualmente los seis casos del servicio de tarjetas (pruebas del desarrollador).
  - [x] Automatizar las pruebas unitarias del servicio de tarjetas.
- [x] B3. Buscar por nombre y filtrar por banco, beneficio, membresía e importe fijo conocido con moneda y paginación.
- [x] B3. Consultar detalle financiero y comparar dos o tres tarjetas publicadas con fuentes, vigencia y advertencias en la API.
- [x] Implementar [recomendaciones por perfil](11-recommendations.md) en la API.
- [x] Implementar la [simulación anual de pago total](10-annual-simulation.md) en la API.
- [ ] Gestionar errores de la API.
- [x] Documentar los endpoints actuales con OpenAPI.
  - [x] Registrar el listado y el detalle de tarjetas en Swagger y describir el error 404 del detalle.
  - [x] Documentar el esquema JSON y un ejemplo del error 404.
- [x] Ejecutar pruebas de integración de salud, bancos y tarjetas con SQLite.
  - [x] Verificar manualmente los estados 200, 404 y 422 y ejecutar ocho casos de tarjetas con TestClient (desarrollador).
  - [x] Resolver la advertencia de Starlette al importar TestClient mediante la incorporación de httpx2.
  - [x] Confirmar con `pip check` la consistencia de dependencias, verificar HTTP 200 en salud y repetir los ocho casos HTTP con limpieza de datos (desarrollador).
  - [x] Repetir las verificaciones manuales tras validar identificadores (desarrollador): 10/10 casos de parámetros y 8/8 de regresión HTTP, con rollback y sin advertencias de Starlette.
  - [x] Configurar en `pytest.ini` el descubrimiento, los marcadores y la exclusión de `backend/test_connection.py` desde la raíz (revisión estática).
  - [x] Preparar el aislamiento antes de importar la aplicación con `test_engine` por sesión y `db_session` y `client` por prueba en `backend/tests/conftest.py`.
  - [x] Verificar la colección, la exclusión del diagnóstico y el aislamiento con seis comprobaciones temporales en SQLite (asistente).
  - [x] Verificar HTTP 200 y el JSON exacto de salud con dos pruebas persistentes de TestClient (2/31 casos planificados). Ambas pasaron por archivo, por marcador y en la suite completa. El endpoint solo valida que la API responde.
  - [x] Verificar las cuatro pruebas unitarias de `BankService` con el repositorio simulado (6/31 casos funcionales acumulados).
  - [x] Automatizar cinco consultas de `CreditCardService` con el repositorio simulado (11/31 casos funcionales acumulados).
  - [x] Incorporar los 14 escenarios HTTP de tarjetas y dos adicionales con datos ficticios.

  - [x] Homogeneizar la validación de identificadores positivos de bancos y tarjetas y comprobar las restricciones en OpenAPI.
  - [x] Corregir el aislamiento de las variables de entorno y verificar con TestClient y SQLite en memoria los casos de bancos (6/6), tarjetas (14/14), salud (200) y limpieza tras el rollback (asistente).
  - [x] Incorporar ocho casos HTTP de bancos (17/31 casos funcionales acumulados y dos adicionales).

  - [x] Verificar el aislamiento con 10 casos persistentes y ejecutar la suite completa en orden normal e inverso.

  - [x] Validar los tres identificadores BIGINT con seis casos de frontera.

  - [x] Probar el desempate por ID en bancos y unificar los tipos de retorno.

  - [x] Contrastar ejemplos y esquemas de OpenAPI con la API aislada.

  - [x] Convertir requirements a UTF-8 sin BOM conservando las 38 versiones.

  - [x] Verificar unicidad por banco, integridad referencial y rollback en SQLite.

La suite inicial cubrió 31/31 casos funcionales planificados y cuatro adicionales. El versionado elevó el total a 113 pruebas. B1 añadió 28 casos y pasaron las 141 pruebas (42 unitarias y 99 de integración). Antes del despliegue público quedan pendientes la separación de roles y la verificación efectiva de RLS y privilegios en el entorno de destino. Siguen pendientes la revisión de conexiones y aislamiento y la medición de cobertura.

Actividades del frontend:

- [x] Configurar React y Vite.
- [x] Configurar Tailwind CSS.
- [x] Diseñar la identidad visual.
- [x] Implementar página de inicio.
- [x] Implementar catálogo.
- [x] Implementar detalle de tarjetas.
- [x] Implementar comparador.
- [x] Implementar cuestionario financiero.
- [x] Implementar pantalla de resultados.
- [x] Implementar simulador financiero.
- [x] Integrar frontend y backend.
- [x] Validar diseño responsive.

B6 se verificó con seis pruebas de navegador en dos tamaños de pantalla, FastAPI con SQLite local y una compilación de producción. La demostración usa tarjetas ficticias. [Guía de ejecución](../frontend/README.md)

Entregables:

- API REST funcional.
- Aplicación web funcional.
- Documentación de endpoints.
- Pruebas de integración.

### Fase 5. Cloud Computing y DevOps

Objetivo:

Publicar el MVP mediante infraestructura
administrada y automatizar los controles
de calidad del software.

Actividades:

- [ ] Configurar Docker para desarrollo local.
- [x] Configurar variables de entorno.
- [x] Configurar GitHub Actions para el backend con permisos de lectura y pruebas aisladas en SQLite.
  - [x] Integrar CreditCard en `develop` mediante el [PR #3](https://github.com/lRen1505/osakard-finance/pull/3) y verificar `904b7f0` con 61 pruebas locales, `pip check` y [Backend CI](https://github.com/lRen1505/osakard-finance/actions/runs/49717960548).
  - [x] Activar CI en push a `main`, `develop` y `feature/**` y en pull requests hacia `main` y `develop`.
  - [x] Validar la instalación limpia y `pip check` en Ubuntu 24.04 con Python 3.11.
- [x] Automatizar pruebas del backend. [Backend CI #1](https://github.com/lRen1505/osakard-finance/actions/runs/49219097712) pasó 9/9 unitarias, 52/52 de integración y 61/61 en la suite completa.
  - [x] Configurar JUnit XML y confirmar la publicación de `backend-test-results`.
  - [ ] Inspeccionar el contenido del XML.
  - [x] Confirmar que el fallo unitario de `7fd3363` mantiene el job en Failure, permite ejecutar integración y la suite completa y publica el artifact ([#3 · 49479199236](https://github.com/lRen1505/osakard-finance/actions/runs/49479199236)).
  - [x] Restaurar las 61 pruebas originales en `41663ca` y confirmar Success con artifact ([#4 · 49479929848](https://github.com/lRen1505/osakard-finance/actions/runs/49479929848)). Consultar las [evidencias y límites de acceso al XML y los logs](../PROJECT_STATUS.md#simulación-controlada-y-recuperación).
- [x] Automatizar la instalación con lockfile, el build de Vite y ocho pruebas del frontend en Ubuntu con Chromium y la API de demostración. [PR #13](https://github.com/lRen1505/osakard-finance/pull/13)
- [ ] Configurar controles de seguridad.
  - [x] Verificar el [Ruleset de main y develop](https://github.com/lRen1505/osakard-finance/rules/29635945) con PR obligatorio, rama actualizada y `Backend Tests` requerido.
  - [x] Fijar las tres acciones por SHA completo y conservar permisos mínimos.
  - [x] Configurar la cancelación por workflow y referencia.
  - [x] Definir la revisión semanal de GitHub Actions en Dependabot.
  - [ ] Verificar la primera revisión de Dependabot en la rama predeterminada y la cancelación de ejecuciones solapadas en una misma referencia.
  - [x] Incorporar RLS y revocaciones de privilegios sobre tablas y secuencias en las migraciones del catálogo.
  - [x] Validar manualmente RLS y privilegios de acceso en Supabase (verificación del desarrollador).
  - [x] Definir logins separados para API y ETL y verificar sus permisos efectivos, secuencias y RLS con datos ficticios en PostgreSQL 16 desechable. [Ensayo reproducible](../scripts/verify_database_roles.py)
  - [ ] Aprovisionar y validar los roles en el entorno de destino con autorización independiente.
- [ ] Configurar base de datos Cloud.
  - [x] Reproducir la base histórica en PostgreSQL 17 desechable y verificar identidades, RLS y permisos conservando TEMPORARY de PUBLIC. [Criterios de lanzamiento, guía de usabilidad y primer catálogo propuesto](14-release-readiness.md)
- [ ] Desplegar backend en Vercel.
- [ ] Desplegar frontend en Vercel.
- [ ] Validar conexiones y permisos.
- [ ] Ejecutar pruebas de despliegue.
- [ ] Realizar pruebas de usabilidad.
- [ ] Publicar la versión MVP v0.1.0.

Entregables:

- Aplicación pública.
- Pipeline CI/CD.
- Infraestructura documentada.
- Reporte de pruebas.
- Release v0.1.0.

### Fase 6. Inteligencia artificial

Objetivo:

Incorporar un asistente financiero capaz
de explicar información bancaria verificable.

Actividades:

- [ ] Evaluar modelos de lenguaje gratuitos.
- [ ] Configurar Ollama en entorno local.
- [ ] Recopilar documentación autorizada.
- [ ] Procesar documentos financieros.
- [ ] Evaluar modelos de embeddings.
- [ ] Implementar recuperación de información.
- [ ] Diseñar arquitectura RAG.
- [ ] Implementar Osaka AI.
- [ ] Incorporar referencias a las fuentes.
- [ ] Integrar el motor financiero.
- [ ] Evaluar exactitud de las respuestas.
- [ ] Implementar controles contra alucinaciones.

Entregables:

- Asistente Osaka AI.
- Pipeline de documentos.
- Sistema de recuperación de información.
- Pruebas de respuestas generadas.

El despliegue público de la inteligencia
artificial dependerá de la disponibilidad
de infraestructura gratuita adecuada.

La ejecución local será una alternativa
válida para el portafolio profesional.

### Fase 7. Cloud Analytics

Objetivo:

Ampliar el proyecto mediante automatización,
arquitectura Cloud y análisis de datos.

Actividades Cloud:

- [x] Configurar laboratorio local MiniStack con S3, SQS, IAM, Lambda y CloudWatch mediante Terraform (validación del desarrollador).
- [x] Implementar el [adaptador de eventos del ETL](12-cloud-etl.md) con datos ficticios y verificarlo en aislamiento.
- [x] Desplegar el ZIP y confirmar la activación de Lambda desde S3 y SQS (desarrollador). La importación falló en Alpine.
- [x] Validar la importación en [Lambda Python 3.11](13-ministack-runtime.md) y la conectividad local desde Docker.
- [x] Validar el recorrido integral con el ejecutor Docker estricto, la deduplicación, la reentrega y la persistencia tras un reinicio ordenado de MiniStack 1.6.2 (ensayo del desarrollador). [Resultados](13-ministack-runtime.md#resultado-del-ensayo-local)
- [ ] Automatizar procesos ETL.
- [ ] Documentar arquitectura AWS.

Actividades Analytics:

- [ ] Definir indicadores financieros.
- [ ] Crear vistas analíticas.
- [ ] Preparar datos históricos.
- [ ] Diseñar modelo dimensional.
- [ ] Crear dashboard en Power BI.
- [ ] Analizar tasas y membresías.
- [ ] Analizar calidad de datos.
- [ ] Documentar resultados.

Entregables:

- Laboratorio Cloud.
- Pipeline de datos ampliado.
- Modelo analítico.
- Dashboard Power BI.
- Documentación de arquitectura.

### Fase 8. Portafolio profesional

Objetivo:

Presentar Osakard Finance como evidencia
de competencias profesionales en ingeniería
de software, datos y Cloud Computing.

Actividades:

- [ ] Actualizar el README principal.
- [ ] Incorporar diagramas definitivos.
- [ ] Documentar instalación local.
- [ ] Documentar arquitectura implementada.
- [ ] Incorporar capturas de la aplicación.
- [ ] Incorporar resultados de pruebas.
- [ ] Preparar una demostración en video.
- [ ] Documentar decisiones técnicas.
- [ ] Documentar limitaciones del proyecto.
- [ ] Publicar una versión estable.
- [ ] Incorporar el proyecto al CV.
- [ ] Incorporar el proyecto al portafolio.
- [ ] Preparar una presentación técnica.

Entregables:

- Repositorio profesional.
- Aplicación demostrable.
- Video de presentación.
- Documentación técnica.
- Caso de estudio para entrevistas.

## 6. Planificación de sprints

La planificación propuesta comprende
16 semanas posteriores a la fase inicial.

| Sprint | Objetivo | Entregable principal |
|---|---|---|
| S01 | Configuración del entorno | Estructura base y herramientas. |
| S02 | Implementación de PostgreSQL | Esquema relacional y migraciones. |
| S03 | Recopilación bancaria | Primer conjunto de datos reales. |
| S04 | Desarrollo ETL | Catálogo procesado y validado. |
| S05 | Motor financiero | Cálculos de costos y cashback. |
| S06 | Motor de recomendación | Clasificación y API inicial. |
| S07 | Desarrollo backend | API REST e integración inicial. |
| S08 | Desarrollo frontend | Catálogo y comparador. |
| S09 | Integración Full Stack | Cuestionario y simulador. |
| S10 | Testing y CI/CD | Pruebas y automatización. |
| S11 | Despliegue del MVP | Release v0.1.0. |
| S12 | Preparación de Osaka AI | Documentos y recuperación. |
| S13 | Implementación RAG | Asistente financiero experimental. |
| S14 | Laboratorio Cloud | Servicios AWS simulados. |
| S15 | Automatización y Analytics | Pipeline ampliado y modelo analítico. |
| S16 | Power BI y portafolio | Dashboard y demostración profesional. |

La planificación representa una estimación
preliminar y podrá ampliarse según los
resultados de cada sprint.

Las funcionalidades avanzadas no deberán
retrasar la publicación del MVP.

## 7. Cronograma

```mermaid
gantt
    title Osakard Finance - Cronograma referencial
    dateFormat YYYY-MM-DD
    axisFormat %d/%m

    section Ingenieria de datos
    Configuracion del entorno :a1, 2026-12-01, 7d
    Base de datos PostgreSQL :a2, after a1, 7d
    Recopilacion bancaria :a3, after a2, 7d
    Pipeline ETL :a4, after a3, 7d

    section Motor financiero
    Calculos financieros :b1, after a4, 7d
    Motor de recomendacion :b2, after b1, 7d

    section Full Stack
    Backend FastAPI :c1, after b2, 7d
    Frontend React :c2, after c1, 7d
    Integracion Full Stack :c3, after c2, 7d

    section Cloud y DevOps
    Testing y CI/CD :d1, after c3, 7d
    Despliegue MVP :d2, after d1, 7d
    Release MVP :milestone, m1, after d2, 0d

    section Inteligencia artificial
    Preparacion de datos RAG :e1, after d2, 7d
    Osaka AI :e2, after e1, 7d

    section Cloud Analytics
    Laboratorio AWS :f1, after e2, 7d
    Automatizacion y Analytics :f2, after f1, 7d

    section Portafolio
    Power BI y documentacion :g1, after f2, 7d
    Cierre del ciclo inicial :milestone, m2, after g1, 0d
```

Las fechas son referenciales y no representan
compromisos contractuales.

## 8. Hitos del proyecto

| ID | Hito | Criterio de cumplimiento |
|---|---|---|
| H01 | Planificación completada | Documentación inicial terminada. |
| H02 | Base de datos funcional | Tablas y migraciones verificadas. |
| H03 | Catálogo bancario | Datos reales recopilados y validados. |
| H04 | ETL funcional | Procesamiento y carga reproducibles. |
| H05 | Motor financiero | Casos de prueba aprobados. |
| H06 | Motor de recomendación | Clasificación explicable. |
| H07 | API REST | Endpoints documentados y probados. |
| H08 | Aplicación web | Interfaz integrada con el backend. |
| H09 | MVP publicado | Aplicación pública accesible. |
| H10 | Osaka AI | Asistente experimental verificable. |
| H11 | Laboratorio Cloud | Servicios simulados funcionales. |
| H12 | Dashboard analítico | Indicadores y visualizaciones. |
| H13 | Portafolio profesional | Documentación y demostración final. |

## 9. Dependencias principales

```mermaid
flowchart TD
    A["Planificacion"] --> B["Base de datos"]
    B --> C["Recopilacion bancaria"]
    C --> D["Pipeline ETL"]
    D --> E["Motor financiero"]
    E --> F["Motor de recomendacion"]
    F --> G["API REST"]
    G --> H["Frontend"]
    H --> I["Pruebas e integracion"]
    I --> J["CI/CD"]
    J --> K["MVP publicado"]

    K --> L["Osaka AI"]
    K --> M["Laboratorio AWS"]
    D --> N["Power BI"]

    L --> O["Portafolio profesional"]
    M --> O
    N --> O
    K --> O
```

La publicación del MVP dependerá de la
disponibilidad de información bancaria
validada y de la correcta integración
de sus componentes.

## 10. Gestión del Product Backlog

El Product Backlog estará compuesto por
las funcionalidades, mejoras, errores
y actividades pendientes del proyecto.

Cada tarea deberá contar con:

- Identificador.
- Título.
- Descripción.
- Prioridad.
- Fase.
- Estimación.
- Criterios de aceptación.
- Estado.
- Requerimiento asociado, cuando corresponda.

Las tareas se registrarán mediante
GitHub Issues y GitHub Projects.

## 11. Tablero Kanban

| Estado | Descripción |
|---|---|
| Backlog | Actividades identificadas. |
| Ready | Actividades listas para iniciar. |
| In Progress | Actividades en desarrollo. |
| In Review | Actividades en revisión. |
| Testing | Actividades en validación. |
| Done | Actividades completadas. |

Se procurará limitar a dos las actividades
simultáneas en estado In Progress.

El objetivo es evitar la dispersión y
facilitar la finalización de entregables.

## 12. Etiquetas de GitHub

| Label | Finalidad |
|---|---|
| documentation | Documentación. |
| enhancement | Nuevas funcionalidades. |
| bug | Corrección de errores. |
| data-engineering | Procesamiento de datos. |
| database | Base de datos. |
| backend | Desarrollo backend. |
| frontend | Desarrollo frontend. |
| cloud | Infraestructura Cloud. |
| devops | Automatización y CI/CD. |
| artificial-intelligence | Inteligencia artificial. |
| analytics | Análisis de datos. |
| testing | Pruebas de software. |
| security | Seguridad. |
| priority-high | Prioridad alta. |
| priority-medium | Prioridad media. |
| priority-low | Prioridad baja. |
| mvp | Actividades del MVP. |

## 13. Plantilla para GitHub Issues

### Título

Descripción breve de la actividad.

### Descripción

Explicación del problema o funcionalidad
que deberá desarrollarse.

### Requerimientos asociados

Identificadores de los requerimientos
relacionados con la actividad.

### Tareas

- [ ] Implementar la funcionalidad.
- [ ] Ejecutar las pruebas.
- [ ] Actualizar la documentación.

### Criterios de aceptación

Condiciones verificables que deberá
cumplir la actividad.

### Prioridad

Alta, media o baja.

### Definition of Done

- [ ] Código implementado.
- [ ] Pruebas aprobadas.
- [ ] Documentación actualizada.
- [ ] Cambios versionados.

## 14. Estrategia de ramas

| Rama | Finalidad |
|---|---|
| main | Versión estable. |
| develop | Integración de funcionalidades. |
| feature/* | Desarrollo de funcionalidades. |
| fix/* | Corrección de errores. |
| docs/* | Cambios de documentación. |

Ejemplos:

- feature/database-setup
- feature/banking-etl
- feature/financial-engine
- feature/recommendation-engine
- feature/card-catalog
- feature/osaka-ai
- fix/cashback-calculation
- docs/update-architecture

Los cambios de implementación deberán
integrarse mediante Pull Requests.

La estrategia podrá simplificarse si
resulta innecesaria para el tamaño
del equipo de desarrollo.

## 15. Convención de commits

Se utilizará Conventional Commits.

Formato:

    tipo: descripcion del cambio

Tipos principales:

| Tipo | Finalidad |
|---|---|
| feat | Nueva funcionalidad. |
| fix | Corrección de errores. |
| docs | Documentación. |
| test | Pruebas. |
| refactor | Mejora interna del código. |
| chore | Mantenimiento. |
| ci | Integración continua. |
| build | Configuración de construcción. |

Ejemplos:

    feat: implement banking catalog
    feat: add PostgreSQL models
    fix: correct annual cashback calculation
    docs: update database schema
    test: validate financial calculations
    ci: configure backend tests

No será obligatorio utilizar inglés en
todos los commits, pero se mantendrá
una convención consistente.

## 16. Estrategia de versionamiento

Se utilizará versionamiento semántico
como referencia para las publicaciones.

Formato:

    MAJOR.MINOR.PATCH

Roadmap de versiones:

| Versión | Alcance |
|---|---|
| v0.1.0 | MVP funcional. |
| v0.2.0 | Motor financiero ampliado y automatización. |
| v0.3.0 | Osaka AI. |
| v0.4.0 | Usuarios y optimización financiera. |
| v0.5.0 | Analytics y alertas. |
| v1.0.0 | Primera versión estable. |

El orden y contenido de las versiones
podrán modificarse según la validación
del producto.

Los laboratorios técnicos y prototipos
experimentales no implicarán necesariamente
una nueva versión pública del producto.

## 17. Indicadores de seguimiento

| Indicador | Medición |
|---|---|
| Avance del backlog | Tareas completadas / tareas planificadas. |
| Cumplimiento del sprint | Tareas completadas / tareas comprometidas. |
| Defectos abiertos | Cantidad de errores pendientes. |
| Pruebas exitosas | Pruebas aprobadas / pruebas ejecutadas. |
| Calidad de datos | Registros válidos / registros procesados. |
| Trazabilidad | Productos con fuente / productos publicados. |
| Cobertura bancaria | Entidades registradas. |
| Cobertura de productos | Tarjetas registradas. |
| Costo de infraestructura | Gasto mensual real. |

El porcentaje de tareas completadas
no se interpretará automáticamente
como avance exacto del producto.

También deberán evaluarse la complejidad,
la calidad y los entregables funcionales.

## 18. Gestión de riesgos

| ID | Riesgo | Probabilidad | Impacto | Respuesta |
|---|---|---|---|---|
| R01 | Datos bancarios incompletos | Alta | Alto | Recopilación y validación manual. |
| R02 | Restricciones de extracción | Alta | Alto | Utilizar fuentes autorizadas. |
| R03 | Cambios en servicios gratuitos | Media | Alto | Mantener alternativas locales. |
| R04 | Errores financieros | Media | Alto | Pruebas automatizadas. |
| R05 | Exceso de funcionalidades | Alta | Alto | Controlar el alcance del MVP. |
| R06 | Exposición de credenciales | Media | Alto | Gestionar secretos y permisos. |
| R07 | Respuestas incorrectas de IA | Media | Alto | RAG, referencias y evaluación. |
| R08 | Retrasos en el desarrollo | Media | Medio | Repriorizar el backlog. |
| R09 | Baja disponibilidad del desarrollador | Media | Medio | Ajustar los sprints. |
| R10 | Incompatibilidad tecnológica | Media | Medio | Realizar pruebas tempranas. |

La probabilidad y el impacto corresponden
a valoraciones cualitativas iniciales.

## 19. Presupuesto del proyecto

| Recurso | Presupuesto objetivo |
|---|---|
| GitHub | S/ 0 |
| Visual Studio Code | S/ 0 |
| Python | S/ 0 |
| React | S/ 0 |
| FastAPI | S/ 0 |
| PostgreSQL | S/ 0 |
| Supabase Free | S/ 0 |
| Vercel Hobby | S/ 0 |
| GitHub Actions | S/ 0 |
| Power BI Desktop | S/ 0 |
| Ollama en entorno local | S/ 0 |
| LocalStack, si aplica plan gratuito | S/ 0 |

Presupuesto objetivo de infraestructura:

    S/ 0 mensuales

La viabilidad económica dependerá de los
límites y condiciones vigentes de los
servicios seleccionados.

El presupuesto no incluye electricidad,
conectividad a Internet, equipamiento
ni tiempo de desarrollo.

## 20. Criterios de cierre del MVP

El MVP se considerará terminado cuando:

- [ ] El catálogo bancario esté disponible.
- [ ] Los datos publicados sean verificables.
- [ ] El comparador funcione correctamente.
- [ ] El motor de recomendación esté probado.
- [ ] El simulador financiero sea funcional.
- [ ] La API esté documentada.
- [ ] El frontend sea responsive.
- [ ] Las pruebas críticas estén aprobadas.
- [ ] Las credenciales estén protegidas.
- [ ] El repositorio esté actualizado.
- [ ] La aplicación sea accesible públicamente.
- [ ] Las limitaciones estén documentadas.

## 21. Criterios de éxito profesional

El proyecto deberá demostrar competencias en:

### Ingeniería de software

- Arquitectura modular.
- Desarrollo backend.
- Desarrollo frontend.
- Diseño de API REST.
- Pruebas de software.

### Ingeniería de datos

- Extracción de información.
- Transformación de datos.
- Calidad de datos.
- Modelado relacional.
- Automatización de pipelines.

### Cloud Computing

- Servicios administrados.
- Arquitectura serverless.
- Despliegue de aplicaciones.
- Seguridad Cloud.
- Arquitectura orientada a eventos.

### DevOps

- Git y GitHub.
- Integración continua.
- Despliegue continuo.
- Contenedores.
- Gestión de secretos.

### Inteligencia artificial

- Modelos de lenguaje.
- Recuperación de información.
- Arquitectura RAG.
- Evaluación de respuestas.
- Integración con reglas financieras.

### Analytics

- Indicadores de negocio.
- Análisis histórico.
- Modelado dimensional.
- Visualización de datos.
- Power BI.

## 22. Control de versiones

| Versión | Fecha | Descripción |
|---|---|---|
| 1.0 | 30/11/2026 | Roadmap y planificación inicial. |

## 23. Conclusión

Osakard Finance será desarrollado mediante
un enfoque incremental, priorizando la
entrega de funcionalidades verificables
y la calidad de la información.

El roadmap permitirá evolucionar desde
una plataforma de comparación bancaria
hasta una solución financiera inteligente
que integre ingeniería de datos, Cloud
Computing, automatización, inteligencia
artificial y Business Intelligence.

La planificación será revisada conforme
avance el desarrollo y se validen las
necesidades del usuario.

---

Osakard Finance | Project Documentation

### B7 · Controles antes de promover v0.1.0

Preparados el despliegue manual de dos proyectos y el control de permisos de service_role ensayado en PostgreSQL 17. Pendientes de autorización y evidencia: anfitrión de respaldo protegido, restauración real, permisos y migraciones en destino, revisión individual de las tres CMR, piloto con diez participantes, HTTPS, registros, rendimiento y reversión en alojamiento. [Criterios de decisión](15-launch-controls.md).
