
<div align="center">

# 🐾 Osakard Finance

### Smart Financial Decisions

Plataforma inteligente de recomendación y análisis de productos financieros.

![Status](https://img.shields.io/badge/Status-In%20Development-orange)
[![Backend CI en develop](https://github.com/lRen1505/osakard-finance/actions/workflows/backend-ci.yml/badge.svg?branch=develop)](https://github.com/lRen1505/osakard-finance/actions/workflows/backend-ci.yml?query=branch%3Adevelop)
![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?logo=react)
![AWS](https://img.shields.io/badge/AWS-232F3E?logo=amazonwebservices)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)

</div>

El frontend del MVP permite explorar, comparar y simular tarjetas con los contratos de FastAPI. [Probar la demostración local en Windows](frontend/README.md)

---

## 📌 Sobre el proyecto

Osakard Finance es una plataforma Fintech orientada a facilitar la toma de decisiones financieras mediante el análisis de datos, la automatización y la inteligencia artificial.

Su primera versión estará enfocada en la comparación y recomendación personalizada de tarjetas de crédito de las principales entidades bancarias del Perú.

## 🎯 Objetivo

Ayudar a los usuarios a identificar los productos financieros que mejor se adapten a sus necesidades, hábitos de consumo y capacidad económica.

## 🚀 Funcionalidades previstas

- Comparador de tarjetas de crédito.
- Motor de recomendaciones personalizadas.
- Simulador de compras en cuotas.
- Calculadora de costos y beneficios anuales.
- Automatización de datos bancarios.
- Asistente financiero Osaka AI.
- Dashboard de análisis financiero.

## 🏦 Mercado inicial

- BCP
- Interbank
- BBVA
- Scotiabank
- Banco Falabella

## 🛠️ Stack tecnológico propuesto

| Área | Tecnología |
|---|---|
| Frontend | React, Tailwind CSS |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| Data Engineering | Pandas, Scrapy |
| Artificial Intelligence | Ollama, RAG |
| Cloud Computing | AWS, LocalStack |
| DevOps | Docker, GitHub Actions |
| Business Intelligence | Power BI |
| Version Control | Git, GitHub |

## 🗺️ Roadmap

Con la API en ejecución, abre `/docs` para consultar Swagger o `/openapi.json` para descargar el contrato. Los ejemplos son ficticios. `GET /api/v1/health` comprueba la disponibilidad de la API sin consultar la base de datos.

La API permite consultar bancos y tarjetas activas de bancos activos. El listado `GET /api/v1/credit-cards/` admite el filtro opcional `bank_id`. El detalle se consulta con `GET /api/v1/credit-cards/{card_id}`. Los identificadores de banco y tarjeta deben estar entre 1 y 9223372036854775807, inclusive. Los valores fuera del rango producen HTTP 422. Consulta el [estado del proyecto](PROJECT_STATUS.md) para conocer las verificaciones realizadas.


- [x] Fase 1 - Documentación e investigación.
- [ ] Fase 2 - Ingeniería de datos.
- [ ] Fase 3 - Motor de recomendación.
- [ ] Fase 4 - Desarrollo Full Stack.
- [ ] Fase 5 - Cloud Computing y DevOps.
- [ ] Fase 6 - Inteligencia artificial.
- [ ] Fase 7 - Cloud Analytics.
- [ ] Fase 8 - Portafolio profesional.

**Próxima fase:** Ingeniería de datos.

**Primera versión objetivo:** MVP v0.1.0.


## Recomendaciones

`POST /api/v1/recommendations` devuelve hasta tres alternativas explicadas según el perfil temporal, el beneficio anual estimado y las preferencias. Puede abstenerse si faltan datos verificables. La decisión de aprobación corresponde al banco. Consulta el [ejemplo de perfil y los criterios de clasificación](docs/11-recommendations.md).

## Simulación anual

El [simulador financiero](docs/10-annual-simulation.md) recibe gastos mensuales en PEN mediante `POST /api/v1/simulations/annual`. Calcula cashback, membresía, otros costos y beneficio anual para pago total. Si falta evidencia, devuelve importes desconocidos como `null`. Requiere el esquema de la revisión `f832ad1c2470`, ensayada solo en PostgreSQL local. No almacena el perfil.

## ETL local por eventos

Para el ZIP desplegado, seguir la [guía del ejecutor Docker](docs/13-ministack-runtime.md). La [guía de MiniStack](docs/12-cloud-etl.md) explica el recorrido S3 → SQS → Lambda → PostgreSQL aislado, cómo generar el ZIP y cómo verificar reintentos con datos ficticios. La copia en `infrastructure/terraform/local` conserva el laboratorio original. El estado y el despliegue pertenecen al desarrollador fuera del repositorio. No ejecutar Terraform desde la copia.

## Catálogo bancario

| Ruta | Uso |
|---|---|
| `GET /api/v1/catalog/cards` | Buscar por nombre y filtrar las publicaciones visibles. |
| `GET /api/v1/catalog/cards/{card_id}` | Consultar banco, tarjeta, condiciones, fuentes, fechas y advertencias. |
| `POST /api/v1/comparisons` | Enviar `{"card_ids":[1,2]}` con dos o tres identificadores distintos del catálogo. La consulta conserva el orden y no escribe datos. |

Ejemplo de filtro para membresías fijas en soles de hasta 100 antes de exoneraciones, sin presuponer que existan coincidencias:

```text
GET /api/v1/catalog/cards?fee_type=annual_membership&currency=PEN&max_amount=100&limit=10
```

También puedes combinar `q`, `bank_id`, `reward_type`, `membership` (`free`, `paid`, `unknown`) y `offset`. La respuesta incluye `has_more`. Un catálogo vacío es válido si no hay publicaciones visibles. Los importes desconocidos no se cuentan como cero. Consulta las [reglas de comparación](docs/06-arquitectura.md) antes de interpretar los resultados.

El [ETL de B2](docs/09-banking-etl.md) valida un lote de 25 tarjetas de cinco bancos. Ejecuta `python -m pipelines.catalog` desde la raíz para revisarlo sin conexión. Las observaciones de membresías y exoneraciones requieren revisión humana antes de su publicación. Las pruebas de carga usan bases aisladas.

## Versiones financieras y fuentes

| Consulta pública | Resultado |
|---|---|
| `GET /api/v1/credit-cards/{card_id}/versions/current` | Versión publicada con su fuente, fechas oficiales y momentos de observación y publicación. |
| `GET /api/v1/data-sources/{source_id}` | Evidencia vinculada a una versión visible, con entidad, URL y fecha de consulta. |
| `GET /api/v1/credit-cards/{card_id}/financial-conditions` | Versión vigente con tasas, comisiones, membresías y exoneraciones, recompensas por categoría, requisitos y fuentes por condición. |
| `GET /api/v1/spending-categories/` | Categorías activas ordenadas por nombre. Sin categorías devuelve una lista vacía. |

Las rutas con identificador aceptan valores entre 1 y 9223372036854775807. Devuelven 422 para IDs inválidos y 404 cuando no hay publicación visible. Los límites de vigencia conocidos son inclusivos en Perú. Los decimales se devuelven como cadenas. Un valor `null` indica un dato desconocido. Una lista vacía de comisiones no permite afirmar que la tarjeta sea gratuita. Las notas, ejecuciones e incidencias ETL son internas.

El esquema completo requiere las revisiones de [versiones](backend/migrations/versions/b9e240cde817_financial_data_versioning.py), [condiciones](backend/migrations/versions/c8a4913fe620_financial_product_model.py) y [verificación para simulaciones](backend/migrations/versions/f832ad1c2470_simulation_review.py), en ese orden. La aplicación remota queda pendiente de autorización. Las pruebas locales usan datos ficticios y no requieren migrar Supabase.

## Integración continua del backend

El [PR #3](https://github.com/lRen1505/osakard-finance/pull/3) integró el catálogo de tarjetas en `develop` mediante `904b7f0`. Pasaron las 61 pruebas locales y [Backend CI en develop](https://github.com/lRen1505/osakard-finance/actions/runs/49717960548). El [Ruleset de main y develop](https://github.com/lRen1505/osakard-finance/rules/29635945) exige un PR actualizado con la rama de destino y el control `Backend Tests` satisfactorio.

[Backend CI](.github/workflows/backend-ci.yml) se ejecuta en GitHub Actions con cada push a `main`, `develop` o `feature/**` y en pull requests hacia `main` o `develop`. El job instala las dependencias en Ubuntu 24.04 con Python 3.11, ejecuta `pip check` y corre las pruebas unitarias, las de integración y la suite completa con las advertencias tratadas como errores.

En [Backend CI #1](https://github.com/lRen1505/osakard-finance/actions/runs/49219097712) pasaron las 61 pruebas (9 unitarias y 52 de integración). El job duró 45 segundos y la ejecución completa, 49 segundos. GitHub publicó `backend-test-results`, configurado para conservar el reporte JUnit XML durante siete días. La inspección del archivo sigue pendiente.

El workflow solo solicita `contents: read` y fija las acciones mediante SHA completos. Un nuevo envío cancela ejecuciones anteriores del mismo workflow y referencia. Los pushes de ramas distintas y las ejecuciones de pull requests tienen grupos separados. [Dependabot](.github/dependabot.yml) tiene configurada una revisión semanal de las acciones cuando el archivo llegue a la rama predeterminada.

Las pruebas usan SQLite en memoria y datos ficticios. La CI no ejecuta migraciones ni despliegues. Consulta los [resultados y límites de la validación](PROJECT_STATUS.md#integración-continua-del-backend).

## Entorno de pruebas y PostgreSQL

`backend/requirements.txt` usa UTF-8 sin BOM. Desde la raíz, ejecuta `python -m pytest -W error` para reproducir la suite completa sin credenciales reales.

Para validar Alembic en PostgreSQL aislado, comprobar que el esquema efectivo sea `public`, incluida la tabla `alembic_version`. Las revisiones presuponen los roles de Supabase `anon` y `authenticated`, que deben existir también en el entorno de ensayo. El rol de migraciones debe poder crear y administrar tablas y secuencias, activar RLS y revocar privilegios. Verificar que las identidades generen `banks_bank_id_seq` y `credit_cards_card_id_seq` antes de la revisión `4cc94c6387c0`. Su downgrade conserva las restricciones de seguridad. La revisión de permisos efectivos debe hacerse por separado con el rol de ejecución de la API.

## 📂 Documentación del proyecto

### Fase 1 - Investigación y planificación

| N.º | Documento | Estado |
|---|---|---|
| 01 | [Identificación del problema](docs/01-problematica.md) | ✅ Completado |
| 02 | [Análisis de competidores](docs/02-analisis-competidores.md) | ✅ Completado |
| 03 | [Propuesta de valor](docs/03-propuesta-de-valor.md) | ✅ Completado |
| 04 | [Requerimientos del sistema](docs/04-requerimientos.md) | ✅ Completado |
| 05 | [Alcance del MVP](docs/05-alcance-mvp.md) | ✅ Completado |
| 06 | [Arquitectura tecnológica](docs/06-arquitectura.md) | ✅ Completado |
| 07 | [Modelo de datos](docs/07-modelo-de-datos.md) | ✅ Completado |
| 08 | [Roadmap y planificación](docs/08-roadmap.md) | ✅ Completado |

## 🐾 Nuestra identidad

Osakard nace de la combinación de Osaka, nombre de nuestra mascota inspiradora, y Card, que representa el origen del proyecto en el mundo de las tarjetas de crédito.

## ⚠️ Aviso

Osakard Finance es un proyecto tecnológico en desarrollo, independiente de las entidades bancarias. Su finalidad es informativa y educativa.

---

<div align="center">

**Osakard Finance**

Decisiones financieras más inteligentes.

</div>
