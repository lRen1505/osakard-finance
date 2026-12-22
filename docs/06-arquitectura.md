
# 06. Arquitectura tecnológica

| Información | Detalle |
|---|---|
| Proyecto | Osakard Finance |
| Fase | Investigación y planificación |
| Versión | 1.0 |
| Fecha | 30/11/2026 |
| Estado | Arquitectura propuesta |
| Versión del producto | MVP v0.1.0 |

## 1. Introducción

La arquitectura tecnológica de Osakard Finance
establece los componentes, servicios, tecnologías
y mecanismos de comunicación necesarios para
el funcionamiento de la plataforma.

El diseño prioriza la modularidad, seguridad,
mantenibilidad, escalabilidad y eficiencia económica.

## 2. Objetivos de arquitectura

- Separar la interfaz de la lógica de negocio.
- Centralizar la información bancaria.
- Facilitar la incorporación de nuevas entidades.
- Automatizar el procesamiento de datos.
- Garantizar la trazabilidad de la información.
- Proteger los datos y credenciales.
- Facilitar las pruebas automatizadas.
- Minimizar los costos de infraestructura.
- Permitir futuras integraciones con IA.

## 3. Estilo arquitectónico

Osakard Finance utilizará una arquitectura de
tres capas complementada por un backend modular,
servicios administrados en la nube y un pipeline ETL.

Capas principales:

1. Capa de presentación.
2. Capa de lógica de negocio.
3. Capa de persistencia de datos.

El pipeline de ingeniería de datos operará de
forma independiente respecto a las solicitudes
realizadas por los usuarios.

No se utilizarán microservicios durante el MVP,
debido a la complejidad operativa que implican.

## 4. Diagrama de arquitectura lógica

```mermaid
flowchart TD
    U["Usuario final"]

    subgraph FRONTEND["Capa de presentación - Vercel"]
        REACT["React + Vite"]
        UI["Tailwind CSS"]
    end

    subgraph BACKEND["Capa de negocio - FastAPI"]
        API["REST API"]
        CAT["Módulo de catálogo"]
        REC["Motor de recomendación"]
        FIN["Motor financiero"]
        VAL["Validación de datos"]
        ORM["SQLAlchemy"]
    end

    subgraph DATABASE["Capa de persistencia - Supabase"]
        DB[("PostgreSQL")]
    end

    subgraph ETL["Ingeniería de datos"]
        EXT["Extracción autorizada"]
        TRA["Transformación"]
        QA["Validación"]
        LOAD["Carga"]
        EXT --> TRA --> QA --> LOAD
    end

    subgraph SOURCES["Fuentes externas"]
        SBS["SBS"]
        BANKS["Entidades bancarias"]
        PDF["Tarifarios y documentos"]
    end

    subgraph DEVOPS["DevOps"]
        GIT["GitHub Repository"]
        CI["GitHub Actions"]
        TEST["Pruebas automatizadas"]
        GIT --> CI --> TEST
    end

    U -->|HTTPS| REACT
    UI --- REACT
    REACT -->|REST / JSON| API

    API --> CAT
    API --> REC
    API --> FIN
    API --> VAL

    CAT --> ORM
    REC --> ORM
    REC --> FIN
    ORM <-->|SQL / TLS| DB

    SBS --> EXT
    BANKS --> EXT
    PDF --> EXT
    LOAD --> DB

    TEST -.-> API
    TEST -.-> REACT
    CI -.-> ETL

    classDef frontend fill:#0C1729,color:#fff
    classDef backend fill:#dff5ef,color:#12554e
    classDef database fill:#e5efff,color:#193e65
    classDef pipeline fill:#fff0d5,color:#694915

    class REACT,UI frontend
    class API,CAT,REC,FIN,VAL,ORM backend
    class DB database
    class EXT,TRA,QA,LOAD pipeline
```

## 5. Capa de presentación

### 5.1 Tecnologías

- React.
- Vite.
- Tailwind CSS.
- JavaScript.

### 5.2 Responsabilidades

- Presentar el catálogo de tarjetas.
- Mostrar información de entidades bancarias.
- Gestionar filtros y búsquedas.
- Presentar comparaciones.
- Recopilar preferencias del usuario.
- Mostrar recomendaciones personalizadas.
- Visualizar simulaciones financieras.
- Informar sobre errores y limitaciones.

### 5.3 Comunicación

El frontend se comunicará con el backend
mediante solicitudes HTTP sobre HTTPS.

El intercambio de información utilizará JSON.

El frontend no tendrá acceso directo a las
credenciales de PostgreSQL.

## 6. Capa de lógica de negocio

### 6.1 Tecnologías

- Python.
- FastAPI.
- Pydantic.
- SQLAlchemy.
- Alembic.
- Uvicorn para desarrollo local.

### 6.2 Responsabilidades

- Procesar solicitudes del frontend.
- Validar datos de entrada.
- Consultar información bancaria.
- Aplicar reglas de negocio.
- Generar recomendaciones.
- Ejecutar cálculos financieros.
- Controlar el acceso a los datos.
- Gestionar respuestas y errores.

### 6.3 Arquitectura interna del backend

El backend utilizará una estructura modular
con separación de responsabilidades.

| Componente | Responsabilidad |
|---|---|
| Routers | Gestionar los endpoints REST. |
| Schemas | Validar solicitudes y respuestas. |
| Services | Ejecutar la lógica de negocio. |
| Repositories | Gestionar operaciones de persistencia. |
| Models | Representar las entidades de datos. |
| Core | Gestionar configuración y seguridad. |
| Tests | Validar el comportamiento del sistema. |

### 6.4 Módulos del backend

| ID | Módulo | Función |
|---|---|---|
| MOD01 | Banks | Gestionar entidades bancarias. |
| MOD02 | Cards | Gestionar tarjetas de crédito. |
| MOD03 | Comparison | Comparar productos financieros. |
| MOD04 | Recommendation | Clasificar tarjetas según el perfil. |
| MOD05 | Financial Engine | Ejecutar cálculos financieros. |
| MOD06 | Data Quality | Validar información bancaria. |
| MOD07 | Administration | Gestionar actualizaciones autorizadas. |

## 7. Capa de persistencia

### 7.1 Tecnologías

- PostgreSQL.
- Supabase.
- SQLAlchemy.
- Alembic.

### 7.2 Responsabilidades

- Almacenar entidades bancarias.
- Almacenar tarjetas de crédito.
- Registrar tasas y costos financieros.
- Gestionar beneficios y recompensas.
- Almacenar requisitos bancarios.
- Registrar fuentes de información.
- Registrar fechas de actualización.
- Mantener la integridad referencial.

### 7.3 Principios de diseño

- Normalización de datos.
- Integridad referencial.
- Restricciones de unicidad.
- Uso de claves primarias y foráneas.
- Identificación de valores desconocidos.
- Trazabilidad de la información.
- Separación entre datos publicados y pendientes.

Los importes monetarios deberán almacenarse
mediante tipos de datos de precisión decimal.

No se utilizarán números de punto flotante
para representar importes financieros críticos.

### 7.4 Gestión de conexiones

El backend desplegado en un entorno serverless
utilizará un mecanismo de agrupación de conexiones
compatible con PostgreSQL y Supabase.

Se evaluará el Transaction Pooler de Supabase
para evitar un exceso de conexiones simultáneas.

Las migraciones administrativas utilizarán una
conexión apropiada para dicha operación.

## 8. Arquitectura de ingeniería de datos

El pipeline ETL permitirá transformar información
bancaria de diferentes fuentes en registros
estandarizados y verificables.

### 8.1 Extracción

Fuentes iniciales:

- Páginas oficiales de bancos.
- Información pública de la SBS.
- Tarifarios bancarios.
- Hojas resumen.
- Documentación oficial.

Tecnologías propuestas:

- Python.
- Requests.
- BeautifulSoup.
- Scrapy.
- Herramientas de procesamiento PDF.
- Recopilación manual controlada.

La extracción automatizada dependerá de las
condiciones de acceso de cada fuente.

### 8.2 Almacenamiento intermedio

Los datos recopilados podrán organizarse
mediante las siguientes zonas:

| Zona | Descripción |
|---|---|
| Raw | Información original recopilada. |
| Processed | Información transformada. |
| Validated | Información revisada y aprobada. |
| Rejected | Registros que presentan errores. |

Estas zonas no implican la contratación
obligatoria de servicios de almacenamiento Cloud.

### 8.3 Transformación

Operaciones principales:

- Estandarización de nombres de entidades.
- Conversión de tipos de datos.
- Normalización de monedas.
- Estandarización de porcentajes.
- Eliminación de duplicados.
- Identificación de valores faltantes.
- Normalización de fechas.
- Clasificación de beneficios.
- Identificación de condiciones de membresía.

### 8.4 Validación

Se aplicarán controles sobre:

- Campos obligatorios.
- Integridad de registros.
- Formatos de datos.
- Duplicidad.
- Rangos válidos.
- Coherencia de tasas y comisiones.
- Procedencia de la información.
- Vigencia de los productos.

Los registros que no superen los controles
deberán revisarse antes de publicarse.

### 8.5 Carga

Los datos aprobados serán almacenados
en PostgreSQL mediante operaciones controladas.

El proceso deberá evitar la creación de
registros duplicados al ejecutarse nuevamente.

### 8.6 Flujo ETL

```mermaid
flowchart LR
    A["Fuentes bancarias"] --> B["Extracción"]
    B --> C["Raw"]
    C --> D["Transformación"]
    D --> E["Validación"]
    E --> F{"Datos válidos?"}
    F -->|Sí| G["Carga PostgreSQL"]
    F -->|No| H["Registros rechazados"]
    H --> I["Revisión"]
    I --> D
```

## 9. Diseño preliminar de la API REST

La API utilizará una estructura versionada
para facilitar futuras modificaciones.

Ruta base propuesta: /api/v1

| Método | Endpoint | Descripción |
|---|---|---|
| GET | /health | Estado del servicio. |
| GET | /banks | Listar entidades bancarias. |
| GET | /banks/{id} | Consultar una entidad. |
| GET | /credit-cards/ | Listar tarjetas activas, incluso sin publicación. |
| GET | /credit-cards/{card_id} | Consultar identidad de tarjeta. |
| GET | /catalog/cards | Buscar y filtrar tarjetas con publicación visible. |
| GET | /catalog/cards/{card_id} | Consultar detalle financiero y evidencia. |
| POST | /comparisons | Comparar tarjetas. |
| POST | /recommendations | Obtener recomendaciones. |
| POST | /simulations/annual | Simular beneficio anual. |

### Reglas de comparación de B3

Las rutas usan el prefijo `/api/v1`. El catálogo y el comparador reutilizan la consulta de versiones visibles. Se exige banco y tarjeta activos, publicación sin sustitución y fechas conocidas compatibles con el día de Lima, incluidos los extremos. Los límites desconocidos generan `incomplete_effective_dates`. Las versiones pendientes, rechazadas o fuera de vigencia no se devuelven. Las fechas de observación, publicación y consulta de fuentes se conservan por separado.

La búsqueda `q` compara texto literal del nombre según la intercalación del motor. Los filtros se combinan por intersección. `max_amount` exige `fee_type` y `currency` sobre la misma comisión fija sin porcentaje. El importe es individual, no un costo total. La membresía base se clasifica solo con una única comisión anual fija con moneda e importe conocidos. Las posibles exoneraciones se muestran sin aplicarse. El resto figura como `unknown` con el aviso «Información no disponible».

La consulta ordena por banco, nombre comercial e ID. Para el tamaño del MVP el servicio filtra la membresía y pagina en memoria tras los filtros SQL. `limit` vale 20 por defecto y admite de 1 a 100. `offset` comienza en cero. Conviene trasladar la paginación al motor al ampliar el catálogo.

La comparación devuelve las fichas completas en el orden solicitado, sin convertir monedas, calcular ahorros ni establecer un ganador. Un ID sin publicación visible produce 404 para toda la selección. Las selecciones repetidas, fuera de rango o con cantidades distintas de dos o tres producen 422. El detalle también devuelve 404 cuando no está disponible.

La advertencia `review_freshness` se activa si la observación o alguna fuente supera 90 días. Es un umbral preventivo de revisión del MVP, independiente de la vigencia contractual. Otros avisos identifican tasas referenciales o incompletas, cargos o beneficios desconocidos, requisitos ausentes, exoneraciones sin aplicar y monedas distintas. Las condiciones anidadas conservan sus propias fuentes.

Los endpoints administrativos públicos no
son obligatorios durante el MVP.

La administración inicial podrá realizarse
mediante scripts protegidos y credenciales
específicas de escritura.

### 9.1 Formato de comunicación

Las solicitudes y respuestas utilizarán JSON.

### 9.2 Documentación

La API será documentada mediante OpenAPI,
utilizando las capacidades de FastAPI.

### 9.3 Códigos de respuesta

| Código | Significado |
|---|---|
| 200 | Solicitud exitosa. |
| 400 | Solicitud incorrecta. |
| 401 | Autenticación requerida. |
| 403 | Acceso no autorizado. |
| 404 | Recurso no encontrado. |
| 422 | Error de validación. |
| 429 | Límite de solicitudes alcanzado. |
| 500 | Error interno del servidor. |
| 503 | Servicio no disponible. |

## 10. Motor de recomendación

Durante el MVP se utilizará un algoritmo
determinista basado en reglas y criterios
de evaluación.

El proceso incluirá:

1. Validación del perfil financiero.
2. Consulta de tarjetas vigentes.
3. Evaluación de requisitos publicados.
4. Identificación de restricciones.
5. Estimación de costos conocidos.
6. Evaluación de beneficios aprovechables.
7. Exclusión de alternativas sin estimación comparable.
8. Clasificación de alternativas.
9. Generación de explicaciones.

El [motor de B5](11-recommendations.md) reutiliza el catálogo y la simulación anual. Ordena por beneficio neto estimado, coincidencias de preferencias, menor costo y finalmente identificador. Devuelve hasta tres alternativas o se abstiene. El perfil se procesa en memoria.

El algoritmo no utilizará información
crediticia privada ni garantizará la
aprobación de productos bancarios.

## 11. Motor financiero

El motor financiero será responsable de
ejecutar cálculos independientes de la
interfaz gráfica y del futuro asistente IA.

Responsabilidades iniciales:

- Calcular consumos anuales.
- Estimar cashback.
- Evaluar límites de recompensas.
- Evaluar membresías aplicables.
- Considerar otros costos conocidos.
- Estimar el beneficio financiero neto.
- Identificar simulaciones incompletas.

Los cálculos monetarios utilizarán
aritmética decimal y reglas de redondeo
documentadas.

## 12. Arquitectura Cloud

### 12.1 Despliegue del MVP

| Componente | Servicio propuesto |
|---|---|
| Frontend | Vercel Hobby |
| Backend | Vercel Functions |
| Base de datos | Supabase Free |
| Repositorio | GitHub |
| Integración continua | GitHub Actions |
| Entorno local | Docker Compose |

El frontend y el backend podrán publicarse
como proyectos independientes de Vercel
dentro del mismo repositorio GitHub.

La configuración definitiva dependerá
de las pruebas de integración y despliegue.

### 12.2 Modelo de servicios Cloud

| Servicio | Modelo |
|---|---|
| Vercel | PaaS / plataforma administrada |
| Vercel Functions | FaaS / Serverless |
| Supabase | BaaS / DBaaS |
| GitHub Actions | CI/CD administrado |

El uso de servicios administrados permitirá
reducir la necesidad de gestionar servidores
y sistemas operativos directamente.

### 12.3 Restricciones económicas

El MVP tendrá un presupuesto objetivo
de S/ 0 en servicios de infraestructura.

El plan Hobby de Vercel será utilizado
únicamente para una demostración personal
y no comercial.

Supabase Free puede suspender temporalmente
proyectos con baja actividad.

No se contratarán recursos de AWS de pago
durante esta etapa.

Los límites y condiciones de los proveedores
deberán revisarse antes de cada despliegue.

## 13. Laboratorio AWS

Se propone desarrollar posteriormente
un laboratorio independiente utilizando
LocalStack para simular determinados
servicios de AWS.

| Servicio AWS | Aplicación conceptual |
|---|---|
| Amazon S3 | Almacenamiento de datos originales. |
| AWS Lambda | Procesamiento de eventos. |
| Amazon SQS | Cola de procesamiento. |
| Amazon EventBridge | Programación de eventos. |
| Amazon API Gateway | Exposición de servicios API. |

Arquitectura conceptual:

```mermaid
flowchart LR
    A["Fuentes bancarias"] --> B["Extractor Python"]
    B --> C["Amazon S3"]
    C --> D["Amazon SQS"]
    D --> E["AWS Lambda"]
    E --> F["PostgreSQL"]
    G["EventBridge"] --> B
```

Los servicios representados serán simulados
cuando estén disponibles en el plan autorizado
de LocalStack.

Este laboratorio no formará parte de la
infraestructura pública del MVP.

Su finalidad será demostrar conocimientos
de arquitectura AWS y procesamiento de eventos
sin contratar recursos Cloud de pago.

## 14. Arquitectura de seguridad

### 14.1 Seguridad de aplicaciones

- Validación de entradas mediante Pydantic.
- Consultas parametrizadas.
- Uso de HTTPS.
- Configuración restrictiva de CORS.
- Gestión segura de errores.
- Limitación de solicitudes.
- Control de acceso administrativo.

### 14.2 Seguridad de la base de datos

- Principio de mínimo privilegio.
- Credenciales separadas por responsabilidad.
- Usuario de solo lectura para consultas públicas.
- Usuario de escritura para procesos autorizados.
- Restricciones de acceso a tablas y esquemas.
- Comunicación cifrada mediante TLS.

### 14.3 Gestión de secretos

Las credenciales deberán almacenarse mediante
variables de entorno y mecanismos de secretos
de las plataformas correspondientes.

Ejemplos:

- DATABASE_URL
- DATABASE_ADMIN_URL
- ALLOWED_ORIGINS
- APP_ENV

No se almacenarán credenciales reales dentro
del repositorio GitHub.

El archivo .env deberá excluirse mediante
.gitignore.

El archivo .env.example contendrá únicamente
nombres de variables y valores ficticios.

### 14.4 Privacidad

Durante el MVP no se recopilarán:

- Números de tarjetas de crédito.
- Códigos CVV.
- Credenciales bancarias.
- Documentos de identidad.
- Historiales crediticios privados.

Los datos del cuestionario serán procesados
sin exigir una cuenta de usuario.

Se evitará registrar los datos financieros
del cuestionario en los logs del sistema.

## 15. Arquitectura DevOps

### 15.1 Control de versiones

Se utilizará Git y GitHub para gestionar
los cambios del proyecto.

Ramas propuestas:

| Rama | Finalidad |
|---|---|
| main | Código estable. |
| develop | Integración de funcionalidades. |
| feature/* | Desarrollo de funcionalidades. |
| fix/* | Corrección de errores. |
| docs/* | Cambios en documentación. |

### 15.2 Convención de commits

Se utilizará Conventional Commits.

Ejemplos:

- feat: add credit card catalog
- fix: correct cashback calculation
- docs: update architecture documentation
- test: add financial engine tests
- refactor: improve repository structure
- ci: configure automated tests

### 15.3 Integración continua

GitHub Actions ejecutará controles como:

- Instalación de dependencias.
- Validación de código.
- Pruebas unitarias.
- Pruebas de integración.
- Verificación del frontend.
- Verificación de seguridad básica.

### 15.4 Despliegue continuo

El despliegue público deberá realizarse
después de superar los controles establecidos.

Los cambios podrán revisarse mediante
entornos de previsualización antes de
publicarse en el entorno estable.

### 15.5 Flujo CI/CD

```mermaid
flowchart LR
    A["Desarrollador"] --> B["Feature Branch"]
    B --> C["Pull Request"]
    C --> D["GitHub Actions"]
    D --> E{"Pruebas exitosas?"}
    E -->|No| F["Corregir errores"]
    F --> B
    E -->|Sí| G["Revisión y Merge"]
    G --> H["main"]
    H --> I["Deploy Vercel"]
    I --> J["Pruebas de despliegue"]
```

## 16. Entornos del sistema

| Entorno | Descripción |
|---|---|
| Local | Desarrollo y pruebas en la computadora. |
| Testing | Ejecución de pruebas automatizadas. |
| Preview | Validación de cambios antes de publicación. |
| Production | Demostración pública estable. |

Los entornos de pruebas no deberán modificar
la información bancaria del entorno estable.

## 17. Monitoreo y observabilidad

Se propone registrar:

- Estado de la API.
- Errores de aplicación.
- Tiempo de respuesta.
- Ejecuciones del pipeline ETL.
- Cantidad de registros procesados.
- Cantidad de registros rechazados.
- Fecha de última actualización.
- Uso de recursos gratuitos.

Los logs no deberán contener credenciales
ni información financiera personal.

## 18. Estrategia de pruebas

| Tipo | Herramienta propuesta |
|---|---|
| Pruebas unitarias | Pytest |
| Pruebas de API | Pytest / HTTPX |
| Pruebas manuales de API | Postman |
| Pruebas de integración | Pytest |
| Pruebas frontend | Vitest |
| Pruebas de calidad de datos | Python / Pandas |
| Pruebas de despliegue | Smoke tests |

Se priorizarán las pruebas relacionadas con
cálculos financieros, calidad de datos,
recomendaciones y control de acceso.

## 19. Estructura del repositorio

La siguiente estructura representa la
organización objetivo del proyecto:

    osakard-finance/
    |
    |-- README.md
    |-- .gitignore
    |-- .env.example
    |-- docker-compose.yml
    |
    |-- docs/
    |   |-- 01-problematica.md
    |   |-- 02-analisis-competidores.md
    |   |-- 03-propuesta-de-valor.md
    |   |-- 04-requerimientos.md
    |   |-- 05-alcance-mvp.md
    |   |-- 06-arquitectura.md
    |   |-- 07-modelo-de-datos.md
    |   |-- 08-roadmap.md
    |   |-- adr/
    |   |-- diagramas/
    |
    |-- frontend/
    |   |-- src/
    |   |   |-- components/
    |   |   |-- pages/
    |   |   |-- services/
    |   |   |-- hooks/
    |   |   |-- utils/
    |   |-- tests/
    |   |-- package.json
    |
    |-- backend/
    |   |-- app/
    |   |   |-- main.py
    |   |   |-- api/
    |   |   |-- core/
    |   |   |-- models/
    |   |   |-- schemas/
    |   |   |-- services/
    |   |   |-- repositories/
    |   |   |-- db/
    |   |-- migrations/
    |   |-- tests/
    |   |-- requirements.txt
    |
    |-- data/
    |   |-- samples/
    |   |-- schemas/
    |
    |-- pipelines/
    |   |-- extract/
    |   |-- transform/
    |   |-- validate/
    |   |-- load/
    |   |-- tests/
    |
    |-- infrastructure/
    |   |-- docker/
    |   |-- localstack/
    |
    |-- analytics/
    |
    |-- .github/
        |-- workflows/

Las carpetas se incorporarán progresivamente
según las necesidades del desarrollo.

Los documentos de terceros, datos originales
y archivos generados no se publicarán sin
evaluar sus permisos y necesidad.

## 20. Architecture Decision Records

Las decisiones arquitectónicas relevantes
se documentarán mediante ADR.

Ubicación propuesta: docs/adr/

| ID | Decisión |
|---|---|
| ADR001 | Arquitectura de tres capas. |
| ADR002 | Backend modular con FastAPI. |
| ADR003 | PostgreSQL como base de datos. |
| ADR004 | Supabase como DBaaS. |
| ADR005 | Vercel para despliegue no comercial. |
| ADR006 | Separación del pipeline ETL. |
| ADR007 | Motor financiero determinista. |
| ADR008 | LocalStack como laboratorio AWS. |

Cada ADR deberá registrar el contexto,
alternativas, decisión y consecuencias.

## 21. Escalabilidad futura

Si la plataforma incrementa su cantidad
de usuarios o volumen de información,
podrán evaluarse:

- Caché distribuida.
- Procesamiento asíncrono.
- Colas de mensajes.
- Almacenamiento de objetos.
- Automatización mediante eventos.
- Separación de servicios independientes.
- Infraestructura como código.
- Migración hacia AWS.
- Integración de inteligencia artificial.

Estas alternativas no forman parte de
la infraestructura obligatoria del MVP.

## 22. Riesgos arquitectónicos

| Riesgo | Mitigación |
|---|---|
| Límites de servicios gratuitos | Monitorear consumo y mantener un entorno local. |
| Pausa de la base de datos | Documentar el procedimiento de reactivación. |
| Cambios de condiciones de proveedores | Revisar términos y mantener portabilidad. |
| Dependencia de fuentes bancarias | Incorporar métodos alternativos autorizados. |
| Saturación de conexiones | Utilizar pooling compatible con serverless. |
| Datos desactualizados | Registrar vigencia y fechas de consulta. |
| Exposición de credenciales | Utilizar secretos y mínimo privilegio. |
| Errores financieros | Implementar pruebas automatizadas. |
| Complejidad excesiva | Mantener una arquitectura modular simple. |

## 23. Referencias técnicas

- React: https://react.dev/
- Vite: https://vite.dev/
- FastAPI: https://fastapi.tiangolo.com/
- PostgreSQL: https://www.postgresql.org/docs/
- SQLAlchemy: https://docs.sqlalchemy.org/
- Supabase: https://supabase.com/docs/
- Supabase Pricing: https://supabase.com/pricing
- Supabase Connections: https://supabase.com/docs/guides/database/connecting-to-postgres
- Vercel FastAPI: https://vercel.com/docs/frameworks/backend/fastapi
- Vercel Hobby: https://vercel.com/docs/plans/hobby
- Docker: https://docs.docker.com/
- GitHub Actions: https://docs.github.com/en/actions
- LocalStack: https://docs.localstack.cloud/
- LocalStack Pricing: https://www.localstack.cloud/pricing
- Conventional Commits: https://www.conventionalcommits.org/

## 24. Control de versiones

| Versión | Fecha | Descripción |
|---|---|---|
| 1.0 | 30/11/2026 | Diseño arquitectónico inicial. |

## 25. Conclusión

Osakard Finance utilizará una arquitectura
modular, servicios administrados y procesos
de ingeniería de datos independientes.

El diseño permitirá construir una primera
versión funcional con un presupuesto objetivo
de S/ 0 y facilitará la incorporación posterior
de inteligencia artificial, automatización
avanzada y servicios Cloud.

---

Osakard Finance | Project Documentation
