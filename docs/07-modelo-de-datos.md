
# 07. Modelo de datos

| Información | Detalle |
|---|---|
| Proyecto | Osakard Finance |
| Fase | Investigación y planificación |
| Versión | 1.0 |
| Fecha | 30/11/2026 |
| Estado | Diseño propuesto |
| Motor de base de datos | PostgreSQL |
| Servicio Cloud | Supabase |

## 1. Introducción

El modelo de datos de Osakard Finance establece
la estructura necesaria para almacenar, gestionar
y consultar información relacionada con las tarjetas
de crédito del mercado financiero peruano.

El diseño permitirá centralizar información procedente
de diferentes entidades bancarias y proporcionar datos
consistentes al motor de recomendación, comparador
y simulador financiero.

## 2. Objetivos del modelo

- Centralizar información bancaria.
- Evitar la duplicidad de registros.
- Garantizar la integridad referencial.
- Mantener la trazabilidad de los datos.
- Registrar condiciones financieras históricas.
- Facilitar el procesamiento mediante pipelines ETL.
- Proporcionar información al motor de recomendación.
- Facilitar futuras ampliaciones del sistema.

## 3. Tecnologías seleccionadas

| Componente | Tecnología |
|---|---|
| Motor de base de datos | PostgreSQL |
| Base de datos administrada | Supabase |
| Lenguaje de consultas | SQL |
| ORM | SQLAlchemy |
| Migraciones | Alembic |
| Procesamiento de datos | Python y Pandas |
| Validación | Pydantic |
| Visualización futura | Power BI |

## 4. Modelo conceptual

Las entidades principales del sistema serán:

- Entidad bancaria.
- Tarjeta de crédito.
- Versión de condiciones financieras.
- Tasa de interés.
- Comisión o costo financiero.
- Condición de exoneración.
- Beneficio o recompensa.
- Categoría de consumo.
- Requisito bancario.
- Fuente de información.
- Ejecución del proceso ETL.
- Incidencia de calidad de datos.

Una entidad bancaria podrá ofrecer múltiples tarjetas.

Cada tarjeta podrá tener diferentes versiones de
sus condiciones financieras a lo largo del tiempo.

Cada versión podrá contener múltiples tasas,
comisiones, beneficios y requisitos.

## 5. Modelo entidad-relación

```mermaid
erDiagram

    BANKS ||--o{ CREDIT_CARDS : ofrece
    CREDIT_CARDS ||--o{ CARD_VERSIONS : contiene

    CARD_VERSIONS ||--o{ INTEREST_RATES : registra
    CARD_VERSIONS ||--o{ CARD_FEES : incluye
    CARD_VERSIONS ||--o{ CARD_REWARDS : ofrece
    CARD_VERSIONS ||--o{ CARD_REQUIREMENTS : exige

    CARD_FEES ||--o{ WAIVER_RULES : permite

    CARD_REWARDS ||--o{ REWARD_CATEGORIES : aplica
    SPENDING_CATEGORIES ||--o{ REWARD_CATEGORIES : clasifica

    DATA_SOURCES ||--o{ CARD_VERSIONS : respalda
    DATA_SOURCES ||--o{ INTEREST_RATES : respalda
    DATA_SOURCES ||--o{ CARD_FEES : respalda
    DATA_SOURCES ||--o{ CARD_REWARDS : respalda
    DATA_SOURCES ||--o{ CARD_REQUIREMENTS : respalda
    DATA_SOURCES ||--o{ WAIVER_RULES : respalda

    ETL_RUNS o|--o{ CARD_VERSIONS : genera
    ETL_RUNS ||--o{ DATA_QUALITY_ISSUES : detecta

    BANKS {
        bigint bank_id PK
        varchar name
        varchar slug UK
        varchar website_url
        boolean is_active
    }

    CREDIT_CARDS {
        bigint card_id PK
        bigint bank_id FK
        varchar name
        varchar slug
        varchar payment_network
        varchar card_segment
        boolean is_active
    }

    CARD_VERSIONS {
        bigint version_id PK
        bigint card_id FK
        bigint source_id FK
        bigint etl_run_id FK
        integer version_number
        date effective_from
        date effective_to
        timestamp observed_at
        timestamp published_at
        timestamp superseded_at
        varchar validation_status
        boolean fees_verified
        boolean cashback_verified
    }

    INTEREST_RATES {
        bigint rate_id PK
        bigint version_id FK
        bigint source_id FK
        varchar rate_type
        varchar transaction_type
        varchar currency
        decimal min_rate
        decimal max_rate
    }

    CARD_FEES {
        bigint fee_id PK
        bigint version_id FK
        bigint source_id FK
        varchar fee_type
        decimal amount
        varchar currency
        varchar frequency
        varchar charge_method
    }

    WAIVER_RULES {
        bigint waiver_id PK
        bigint fee_id FK
        bigint source_id FK
        varchar rule_type
        decimal minimum_amount
        integer minimum_transactions
        varchar evaluation_period
    }

    CARD_REWARDS {
        bigint reward_id PK
        bigint version_id FK
        bigint source_id FK
        varchar reward_type
        decimal reward_rate
        decimal maximum_reward
        varchar cap_period
        varchar category_scope
    }

    SPENDING_CATEGORIES {
        bigint category_id PK
        varchar name UK
        varchar description
    }

    REWARD_CATEGORIES {
        bigint reward_id PK, FK
        bigint category_id PK, FK
    }

    CARD_REQUIREMENTS {
        bigint requirement_id PK
        bigint version_id FK
        bigint source_id FK
        varchar requirement_type
        decimal minimum_income
        varchar description
    }

    DATA_SOURCES {
        bigint source_id PK
        varchar source_type
        varchar publisher
        varchar source_url
        timestamp retrieved_at
        varchar content_hash
    }

    ETL_RUNS {
        bigint run_id PK
        timestamp started_at
        timestamp finished_at
        varchar status
        integer records_processed
        integer records_rejected
    }

    DATA_QUALITY_ISSUES {
        bigint issue_id PK
        bigint run_id FK
        varchar issue_type
        varchar severity
        varchar description
        varchar status
    }
```

## 6. Diccionario de datos

### 6.1 Tabla: banks

Almacena las entidades bancarias registradas
en Osakard Finance.

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| bank_id | BIGINT | PK | Identificador del banco. |
| name | VARCHAR(150) | NOT NULL | Nombre comercial. |
| slug | VARCHAR(150) | UNIQUE | Identificador legible. |
| website_url | TEXT | NULL | Página web oficial. |
| logo_url | TEXT | NULL | Referencia al logotipo autorizado. |
| is_active | BOOLEAN | NOT NULL | Estado de la entidad. |
| created_at | TIMESTAMPTZ | NOT NULL | Fecha de creación. |
| updated_at | TIMESTAMPTZ | NOT NULL | Última modificación. |

### 6.2 Tabla: credit_cards

Almacena la identidad de los productos bancarios.

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| card_id | BIGINT | PK | Identificador de tarjeta. |
| bank_id | BIGINT | FK | Entidad bancaria. |
| name | VARCHAR(150) | NOT NULL | Nombre comercial. |
| slug | VARCHAR(150) | NOT NULL | Identificador legible. |
| payment_network | VARCHAR(30) | NULL | Visa, Mastercard u otra red. |
| card_segment | VARCHAR(50) | NULL | Clásica, Gold, Platinum u otra. |
| product_url | TEXT | NULL | Página oficial del producto. |
| image_url | TEXT | NULL | Referencia a imagen autorizada. |
| is_active | BOOLEAN | NOT NULL | Disponibilidad del producto. |
| created_at | TIMESTAMPTZ | NOT NULL | Fecha de creación. |
| updated_at | TIMESTAMPTZ | NOT NULL | Última modificación. |

Restricción de unicidad:

    UNIQUE (bank_id, slug)

Los nombres comerciales podrán repetirse entre
diferentes entidades bancarias.

### 6.3 Tabla: card_versions

Registra las versiones de las condiciones
financieras de cada tarjeta.

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| version_id | BIGINT | PK | Identificador de versión. |
| card_id | BIGINT | FK | Tarjeta asociada. |
| source_id | BIGINT | FK | Fuente principal de la versión. |
| etl_run_id | BIGINT | FK, NULL | Ejecución ETL asociada. |
| version_number | INTEGER | NOT NULL | Número de versión. |
| effective_from | DATE | NULL | Inicio de vigencia informado. |
| effective_to | DATE | NULL | Fin de vigencia informado. |
| observed_at | TIMESTAMPTZ | NOT NULL | Fecha de observación. |
| published_at | TIMESTAMPTZ | NULL | Fecha de publicación interna. |
| superseded_at | TIMESTAMPTZ | NULL | Fecha de reemplazo. |
| validation_status | VARCHAR(30) | NOT NULL | Estado de validación. |
| fees_verified | BOOLEAN | NOT NULL DEFAULT FALSE | Cobertura de costos y exoneraciones revisada para pago total en PEN. |
| cashback_verified | BOOLEAN | NOT NULL DEFAULT FALSE | Cobertura de cashback, exclusiones y límites revisada para PEN. |

La revisión `f832ad1c2470` añade ambos campos sin confirmar versiones previas. Su reversión elimina las confirmaciones. La publicación por sí sola no las otorga. Consultar las [reglas de verificación y cálculo](10-annual-simulation.md).

Estados propuestos:

- pending
- validated
- rejected
- published
- superseded

Restricción:

    UNIQUE (card_id, version_number)

Solo podrá existir una versión publicada y
no reemplazada por cada tarjeta.

La fecha de observación no deberá confundirse
con la fecha de vigencia oficial.

### 6.4 Tabla: interest_rates

Almacena las tasas de interés y costos
referenciales publicados por los bancos.

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| rate_id | BIGINT | PK | Identificador de tasa. |
| version_id | BIGINT | FK | Versión de la tarjeta. |
| source_id | BIGINT | FK | Fuente de información. |
| rate_type | VARCHAR(20) | NOT NULL | TEA, TCEA u otro tipo. |
| transaction_type | VARCHAR(50) | NOT NULL | Compras, efectivo u otra operación. |
| currency | CHAR(3) | NOT NULL | PEN o USD. |
| min_rate | NUMERIC(9,4) | NULL | Tasa mínima publicada. |
| max_rate | NUMERIC(9,4) | NULL | Tasa máxima publicada. |
| is_referential | BOOLEAN | NOT NULL | Identifica tasas referenciales. |
| conditions | TEXT | NULL | Condiciones de aplicación. |
| source_locator | TEXT | NULL | Página o sección de la fuente. |

Las tasas se almacenarán en puntos porcentuales.

Ejemplo:

    45.50 representa 45.50%

La TEA y la TCEA se registrarán por separado.

La comparación de tasas deberá considerar
el mismo tipo de operación, moneda y
condiciones de referencia.

### 6.5 Tabla: card_fees

Registra las membresías, comisiones, seguros
y otros costos aplicables a las tarjetas.

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| fee_id | BIGINT | PK | Identificador del costo. |
| version_id | BIGINT | FK | Versión de la tarjeta. |
| source_id | BIGINT | FK | Fuente de información. |
| fee_type | VARCHAR(50) | NOT NULL | Tipo de costo. |
| amount | NUMERIC(14,2) | NULL | Importe fijo publicado. |
| percentage_rate | NUMERIC(9,4) | NULL | Porcentaje aplicable. |
| currency | CHAR(3) | NULL | Moneda del costo. |
| frequency | VARCHAR(30) | NOT NULL | Mensual, anual o por operación. |
| charge_method | VARCHAR(30) | NOT NULL | Fijo, porcentual o variable. |
| calculation_basis | TEXT | NULL | Base sobre la que se calcula. |
| maximum_amount | NUMERIC(14,2) | NULL | Tope del cobro, si corresponde. |
| conditions | TEXT | NULL | Condiciones adicionales. |
| source_locator | TEXT | NULL | Ubicación dentro de la fuente. |

Tipos de costos:

- annual_membership
- insurance
- cash_advance_fee
- foreign_transaction_fee
- other

El costo desconocido deberá registrarse como NULL.

Un costo de S/ 0 solo se registrará cuando
la ausencia de dicho cobro esté confirmada.

### 6.6 Tabla: waiver_rules

Registra las condiciones necesarias para obtener
una exoneración de membresía u otro costo.

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| waiver_id | BIGINT | PK | Identificador de regla. |
| fee_id | BIGINT | FK | Costo asociado. |
| source_id | BIGINT | FK | Fuente de información. |
| rule_type | VARCHAR(50) | NOT NULL | Tipo de condición. |
| minimum_amount | NUMERIC(14,2) | NULL | Consumo mínimo exigido. |
| minimum_transactions | INTEGER | NULL | Cantidad mínima de compras. |
| evaluation_period | VARCHAR(30) | NULL | Periodo de evaluación. |
| currency | CHAR(3) | NULL | Moneda del consumo mínimo. |
| description | TEXT | NOT NULL | Condición oficial. |
| is_machine_evaluable | BOOLEAN | NOT NULL | Indica si puede evaluarse automáticamente. |

Tipos de reglas:

- minimum_monthly_spend
- minimum_annual_spend
- minimum_transactions
- recurring_monthly_purchase
- other

Las condiciones complejas deberán mantenerse
en formato descriptivo hasta que puedan
representarse mediante reglas verificadas.

No se asumirá una exoneración automática
cuando las condiciones sean desconocidas
o no puedan evaluarse correctamente.

### 6.7 Tabla: card_rewards

Almacena los beneficios y programas de
recompensas de cada tarjeta.

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| reward_id | BIGINT | PK | Identificador de beneficio. |
| version_id | BIGINT | FK | Versión de la tarjeta. |
| source_id | BIGINT | FK | Fuente oficial. |
| reward_type | VARCHAR(30) | NOT NULL | Tipo de recompensa. |
| reward_rate | NUMERIC(12,6) | NULL | Tasa de acumulación. |
| reward_unit | VARCHAR(30) | NULL | Porcentaje, puntos o millas. |
| maximum_reward | NUMERIC(14,2) | NULL | Límite de recompensa. |
| cap_period | VARCHAR(30) | NULL | Periodo del límite. |
| category_scope | VARCHAR(30) | NOT NULL | Categorías aplicables. |
| conditions | TEXT | NULL | Condiciones del beneficio. |
| exclusions | TEXT | NULL | Consumos excluidos. |
| is_machine_evaluable | BOOLEAN | NOT NULL | Permite cálculo automático. |
| source_locator | TEXT | NULL | Ubicación dentro de la fuente. |

Tipos de recompensas:

- cashback
- points
- miles
- discount
- other

La tasa de cashback se almacenará en
puntos porcentuales.

Durante el MVP se priorizará el cálculo
automático de cashback verificable.

Los puntos y millas podrán mostrarse en
el catálogo sin asignarles necesariamente
un valor monetario.

Los beneficios superpuestos o con límites
compartidos no se sumarán automáticamente
hasta validar sus reglas de aplicación.

### 6.8 Tabla: spending_categories

Registra las categorías utilizadas para
clasificar los consumos del usuario.

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| category_id | BIGINT | PK | Identificador de categoría. |
| name | VARCHAR(80) | UNIQUE | Nombre de categoría. |
| description | TEXT | NULL | Descripción. |
| is_active | BOOLEAN | NOT NULL | Estado de la categoría. |

Categorías iniciales:

- Supermercados.
- Restaurantes.
- Transporte.
- Combustible.
- Entretenimiento.
- Compras por Internet.
- Viajes.
- Servicios.
- Salud.
- Educación.
- Otros.

La clasificación interna deberá considerar
que cada banco puede definir las categorías
y comercios elegibles de manera diferente.

### 6.9 Tabla: reward_categories

Resuelve la relación muchos a muchos entre
las recompensas y las categorías de consumo.

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| reward_id | BIGINT | PK, FK | Beneficio asociado. |
| category_id | BIGINT | PK, FK | Categoría asociada. |

Clave primaria compuesta:

    PRIMARY KEY (reward_id, category_id)

Una recompensa podrá aplicar a múltiples
categorías de consumo.

Una categoría podrá estar asociada a
múltiples programas de recompensas.

### 6.10 Tabla: card_requirements

Almacena los requisitos publicados para
acceder a una tarjeta de crédito.

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| requirement_id | BIGINT | PK | Identificador del requisito. |
| version_id | BIGINT | FK | Versión de tarjeta. |
| source_id | BIGINT | FK | Fuente de información. |
| requirement_type | VARCHAR(50) | NOT NULL | Tipo de requisito. |
| minimum_income | NUMERIC(14,2) | NULL | Ingreso mínimo publicado. |
| currency | CHAR(3) | NULL | Moneda del ingreso. |
| minimum_age | SMALLINT | NULL | Edad mínima publicada. |
| description | TEXT | NOT NULL | Descripción del requisito. |

Tipos de requisitos:

- minimum_income
- minimum_age
- employment
- credit_evaluation
- documentation
- other

El cumplimiento de los requisitos publicados
no garantiza la aprobación de una tarjeta.

### 6.11 Tabla: data_sources

Permite identificar el origen de la información
financiera almacenada.

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| source_id | BIGINT | PK | Identificador de fuente. |
| source_type | VARCHAR(50) | NOT NULL | Tipo de documento o página. |
| publisher | VARCHAR(150) | NOT NULL | Entidad que publica. |
| title | TEXT | NULL | Título de la fuente. |
| source_url | TEXT | NOT NULL | Dirección de origen. |
| retrieved_at | TIMESTAMPTZ | NOT NULL | Fecha de consulta. |
| published_date | DATE | NULL | Fecha de publicación oficial. |
| content_hash | VARCHAR(64) | NULL | Huella SHA-256 del contenido. |
| notes | TEXT | NULL | Observaciones adicionales. |

Tipos de fuentes:

- official_website
- bank_tariff
- product_document
- sbs
- other_official_source

Una misma URL podrá generar diferentes registros
cuando su contenido sea consultado nuevamente.

Esto permitirá conservar evidencia del origen
y momento de observación de los datos.

### 6.12 Tabla: etl_runs

Registra las ejecuciones del pipeline
de ingeniería de datos.

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| run_id | BIGINT | PK | Identificador de ejecución. |
| pipeline_name | VARCHAR(100) | NOT NULL | Nombre del proceso. |
| started_at | TIMESTAMPTZ | NOT NULL | Inicio de ejecución. |
| finished_at | TIMESTAMPTZ | NULL | Fin de ejecución. |
| status | VARCHAR(30) | NOT NULL | Estado del proceso. |
| records_processed | INTEGER | NOT NULL | Registros procesados. |
| records_inserted | INTEGER | NOT NULL | Registros insertados. |
| records_updated | INTEGER | NOT NULL | Registros actualizados. |
| records_rejected | INTEGER | NOT NULL | Registros rechazados. |
| execution_notes | TEXT | NULL | Observaciones. |

Estados propuestos:

- running
- success
- partial_success
- failed

Esta tabla facilitará la observabilidad
y la generación futura de indicadores.

### 6.13 Tabla: data_quality_issues

Registra las inconsistencias detectadas
durante el procesamiento de datos.

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| issue_id | BIGINT | PK | Identificador de incidencia. |
| run_id | BIGINT | FK | Ejecución ETL asociada. |
| entity_name | VARCHAR(100) | NOT NULL | Entidad afectada. |
| record_reference | TEXT | NULL | Referencia del registro. |
| issue_type | VARCHAR(50) | NOT NULL | Tipo de inconsistencia. |
| severity | VARCHAR(20) | NOT NULL | Nivel de gravedad. |
| description | TEXT | NOT NULL | Detalle del problema. |
| status | VARCHAR(30) | NOT NULL | Estado de resolución. |
| detected_at | TIMESTAMPTZ | NOT NULL | Fecha de detección. |
| resolved_at | TIMESTAMPTZ | NULL | Fecha de resolución. |

Tipos de incidencias:

- missing_value
- duplicate_record
- invalid_format
- inconsistent_rate
- outdated_information
- missing_source
- unsupported_condition

## 7. Relaciones entre entidades

| Entidad origen | Entidad destino | Cardinalidad |
|---|---|---|
| Banks | Credit Cards | 1:N |
| Credit Cards | Card Versions | 1:N |
| Card Versions | Interest Rates | 1:N |
| Card Versions | Card Fees | 1:N |
| Card Versions | Card Rewards | 1:N |
| Card Versions | Card Requirements | 1:N |
| Card Fees | Waiver Rules | 1:N |
| Card Rewards | Spending Categories | N:M |
| Data Sources | Registros financieros | 1:N |
| ETL Runs | Card Versions | 1:N |
| ETL Runs | Data Quality Issues | 1:N |

La relación N:M entre recompensas y categorías
se resolverá mediante reward_categories.

Una versión creada manualmente podrá existir
sin una ejecución ETL asociada.

## 8. Normalización

El diseño buscará cumplir la tercera forma
normal (3FN).

### Primera forma normal (1FN)

- Los campos tendrán valores atómicos.
- No se almacenarán múltiples categorías en
  un único campo de texto separado por comas.
- Cada registro tendrá una clave primaria.

### Segunda forma normal (2FN)

- Los atributos dependerán de la totalidad
  de su clave primaria.
- Las relaciones muchos a muchos utilizarán
  tablas intermedias.

### Tercera forma normal (3FN)

- Se evitarán dependencias transitivas.
- Los datos bancarios se almacenarán en banks.
- Los productos se almacenarán en credit_cards.
- Las condiciones financieras se almacenarán
  en las tablas correspondientes.
- Las fuentes se administrarán independientemente.

La normalización permitirá reducir redundancias
y mejorar la consistencia de la información.

## 9. Gestión de datos históricos

Osakard Finance conservará versiones anteriores
de las condiciones financieras.

Cuando se detecte un cambio relevante:

1. Se recopilará la información actualizada.
2. Se registrará la fuente correspondiente.
3. Se creará una nueva versión de la tarjeta.
4. Se incorporarán sus condiciones completas.
5. Se validará la nueva versión.
6. Se reemplazará la versión publicada anterior.
7. Se publicará la nueva versión.
8. Se conservará el historial.

El reemplazo y la publicación deberán realizarse
dentro de una misma transacción de base de datos.

La versión anterior no deberá eliminarse.

### Publicación en el MVP

El servicio interno publica únicamente versiones validadas, con número positivo y superior al de la publicación que reemplazan. Bloquea la tarjeta en PostgreSQL para serializar publicaciones. Dentro de un punto de guardado marca la versión previa como `superseded`, libera su posición en el índice único parcial y publica la siguiente con la misma marca temporal. Un fallo revierte ambas escrituras. La transacción exterior permanece bajo control del llamador.

El acceso público exige banco y tarjeta activos, estado `published`, publicación no futura y ausencia de reemplazo. Las fechas oficiales conocidas se comparan con el día de Lima, incluidos ambos extremos. Una fecha desconocida no restringe el intervalo. La observación y la consulta de la fuente se muestran por separado. La API excluye notas, hash y metadatos de ejecución.

## 10. Flujo de actualización

```mermaid
flowchart TD

    A["Fuente bancaria"] --> B["Recopilar información"]
    B --> C["Comparar condiciones normalizadas"]
    C --> D{"Existen cambios?"}

    D -->|No| E["Registrar revisión"]
    D -->|Si| F["Crear nueva versión pendiente"]

    F --> G["Validar condiciones"]
    G --> H{"Datos válidos?"}

    H -->|No| I["Registrar incidencia"]
    I --> J["Revisión y corrección"]
    J --> G

    H -->|Si| K["Transacción de publicación"]
    K --> L["Reemplazar versión anterior"]
    L --> M["Publicar nueva versión"]
    M --> N["Actualizar catálogo"]
```

## 11. Reglas de integridad

- Todas las claves primarias serán únicas.
- Las claves foráneas deberán referenciar
  registros existentes.
- Las tasas mínimas no podrán superar
  las tasas máximas cuando ambas existan.
- Los costos monetarios no podrán ser negativos.
- Los porcentajes utilizarán tipos NUMERIC.
- Las monedas utilizarán códigos ISO 4217.
- Las fechas utilizarán formatos estandarizados.
- Los campos desconocidos utilizarán NULL.
- Las fuentes serán obligatorias en los
  registros financieros publicados.
- Las versiones rechazadas no estarán disponibles
  para los usuarios.
- Los datos históricos no se eliminarán
  mediante operaciones ordinarias.
- Solo existirá una versión publicada y
  no reemplazada por cada tarjeta.

Los identificadores se generarán mediante
columnas de identidad de PostgreSQL.

## 12. Índices propuestos

| Tabla | Campos |
|---|---|
| banks | slug |
| credit_cards | bank_id |
| credit_cards | bank_id, slug |
| card_versions | card_id, version_number |
| card_versions | card_id, validation_status |
| interest_rates | version_id, rate_type |
| card_fees | version_id, fee_type |
| card_rewards | version_id, reward_type |
| reward_categories | category_id |
| card_requirements | version_id |
| data_sources | retrieved_at |
| etl_runs | started_at, status |
| data_quality_issues | run_id, status |

Se evitará crear índices redundantes cuando
una clave primaria o restricción UNIQUE
ya proporcione el índice correspondiente.

Se implementará un índice único parcial
para garantizar una sola versión publicada
y no reemplazada por tarjeta.

## 13. Vistas de base de datos

Se propone incorporar vistas para simplificar
las consultas del backend.

| Vista | Finalidad |
|---|---|
| vw_active_cards | Tarjetas vigentes y publicadas. |
| vw_card_financial_conditions | Tasas y costos por tarjeta. |
| vw_card_rewards | Beneficios vigentes. |
| vw_data_quality_summary | Resumen de incidencias ETL. |

Las vistas que integren relaciones uno a muchos
deberán evitar multiplicar comisiones o beneficios
durante las agregaciones.

## 14. Seguridad y acceso

Se propone utilizar diferentes roles de acceso.

| Rol | Permisos |
|---|---|
| app_reader | Lectura de datos publicados. |
| etl_writer | Escritura controlada de datos. |
| catalog_admin | Validación y publicación. |
| migration_admin | Cambios en el esquema. |

Principios:

- Mínimo privilegio.
- Conexiones cifradas.
- Credenciales mediante variables de entorno.
- Separación entre lectura y escritura.
- Restricción de acceso al esquema interno.
- No exposición directa de credenciales al frontend.

La API pública de Supabase no deberá exponer
tablas internas sin una configuración
de permisos y seguridad apropiada.

### Controles implementados en las migraciones

La revisión `c8a4913fe620` sigue a `b9e240cde817`. Agrega ocho tablas con claves foráneas, índices y controles de integridad. Activa RLS y revoca privilegios a `PUBLIC`, `anon` y `authenticated` sobre esas tablas y siete secuencias. La tabla puente `reward_categories` usa clave primaria compuesta. La reversión elimina las ocho tablas con sus datos y requiere respaldo y autorización en un entorno real.

En B1 la membresía anual se registra en `card_fees` como `annual_membership`. Cada exoneración conserva su propia fuente. Los importes admiten PEN o USD cuando se conoce la moneda. Se distingue cero de un dato ausente. El servicio asocia recompensas con categorías activas y conserva las asociaciones históricas. Las incidencias pasan de `open` a `resolved` con una fecha de resolución igual o posterior a la detección.

La revisión `b9e240cde817`, posterior a `4cc94c6387c0`, crea `data_sources`, `etl_runs` y `card_versions`. Define índices de consulta, unicidad por tarjeta y número, el índice parcial de publicación y los índices de las claves de fuente y ejecución. Habilita RLS y revoca permisos de tablas y secuencias a `PUBLIC`, `anon` y `authenticated`. Presupone el esquema `public` y esos roles. Su reversión elimina las tres tablas y su historial en orden inverso de dependencia. Requiere respaldo y autorización antes de aplicarse en una base real.

La revisión `54a50b01ad55` crea `credit_cards` y habilita RLS. La revisión `4cc94c6387c0` habilita RLS en `banks` y `alembic_version`. Ambas revocan los privilegios de tabla de `PUBLIC`, `anon` y `authenticated` sobre sus respectivas tablas. La tercera revisión también revoca los privilegios de esos destinatarios sobre `banks_bank_id_seq` y `credit_cards_card_id_seq`.

El `downgrade()` de la tercera revisión conserva deliberadamente las restricciones. Retroceder el identificador de Alembic deja vigentes esos controles. Restaurar permisos requiere una revisión manual. La configuración definitiva de los roles propuestos sigue pendiente.

## 15. Privacidad de datos

Durante el MVP no se almacenará:

- Número de tarjeta.
- Código CVV.
- Credenciales bancarias.
- DNI.
- Historial crediticio privado.
- Datos personales del titular.
- Información financiera personal persistente.

Los datos del cuestionario serán procesados
temporalmente por el motor de recomendación.

No se registrarán en los logs los ingresos,
gastos o preferencias individuales del usuario.

## 16. Calidad de datos

Se aplicarán las siguientes dimensiones:

| Dimensión | Aplicación |
|---|---|
| Exactitud | Coincidencia con la fuente oficial. |
| Completitud | Disponibilidad de campos requeridos. |
| Consistencia | Coherencia entre datos relacionados. |
| Unicidad | Ausencia de registros duplicados. |
| Actualidad | Revisión periódica de las condiciones. |
| Validez | Cumplimiento de formatos y reglas. |
| Trazabilidad | Identificación de fuentes y fechas. |

Las dimensiones de calidad se evaluarán
durante la ejecución del pipeline ETL.

## 17. Integración con el motor de recomendación

El motor consultará únicamente tarjetas
activas con versiones publicadas.

Flujo general:

1. Recibir el perfil temporal del usuario.
2. Consultar las tarjetas vigentes.
3. Evaluar requisitos conocidos.
4. Consultar costos y tasas.
5. Evaluar las recompensas aplicables.
6. Calcular beneficios y costos verificables.
7. Identificar información insuficiente.
8. Clasificar alternativas comparables.
9. Generar explicaciones.

Cuando existan datos esenciales desconocidos,
el motor deberá abstenerse de presentar
un beneficio neto definitivo.

Para usuarios que financian sus consumos,
el MVP priorizará la información de costos
publicados y advertirá que todavía no calcula
el costo completo del financiamiento.

## 18. Gestión de migraciones

Se utilizará Alembic para controlar
los cambios en la estructura de PostgreSQL.

Cada modificación relevante deberá generar
una migración versionada.

Ejemplos:

- Creación de tablas.
- Incorporación de campos.
- Creación de índices.
- Modificación de restricciones.
- Creación de vistas.
- Actualización de relaciones.

Las migraciones se almacenarán en GitHub
junto con el código fuente.

## 19. Escalabilidad futura

En versiones posteriores podrán incorporarse
las siguientes tablas:

| Tabla | Finalidad |
|---|---|
| users | Gestión de usuarios. |
| user_preferences | Preferencias personales. |
| user_cards | Tarjetas que posee el usuario. |
| simulations | Historial de simulaciones. |
| recommendations | Historial de recomendaciones. |
| promotions | Promociones bancarias temporales. |
| notifications | Alertas de cambios. |
| reward_rules | Reglas avanzadas de recompensas. |
| reward_caps | Límites compartidos de recompensas. |
| ai_documents | Documentación para Osaka AI. |

Estas tablas no forman parte del alcance
obligatorio del MVP.

## 20. Integración futura con Power BI

La base de datos permitirá desarrollar
indicadores relacionados con:

- Cantidad de tarjetas por banco.
- Membresías promedio.
- Distribución de tasas publicadas.
- Beneficios por categoría.
- Evolución de condiciones financieras.
- Cantidad de fuentes procesadas.
- Registros rechazados por el ETL.
- Porcentaje de datos completos.
- Antigüedad de la información.

Se utilizarán vistas analíticas o una capa
de datos independiente cuando sea necesario,
evitando afectar las operaciones de la API.

## 21. Control de versiones

| Versión | Fecha | Descripción |
|---|---|---|
| 1.0 | 30/11/2026 | Diseño inicial del modelo de datos. |

## 22. Conclusión

El modelo de datos de Osakard Finance
permitirá gestionar información bancaria
mediante una estructura relacional,
normalizada, trazable y extensible.

La separación entre productos y versiones
financieras facilitará la actualización
de datos, el análisis histórico y la
implementación del motor de recomendación.

El diseño será validado durante la
implementación de PostgreSQL y las
primeras pruebas de ingeniería de datos.

---

Osakard Finance | Project Documentation
