
# 05. Alcance del MVP

| Información | Detalle |
|---|---|
| Proyecto | Osakard Finance |
| Fase | Investigación y planificación |
| Versión | 1.0 |
| Fecha | 30/11/2026 |
| Estado | Propuesta inicial |
| Versión del producto | MVP v0.1.0 |

## 1. Introducción

El Producto Mínimo Viable (MVP) de Osakard Finance
corresponde a la primera versión funcional de la
plataforma.

Su finalidad es validar la propuesta de valor mediante
un conjunto limitado de funcionalidades que permitan
a los usuarios consultar, comparar y evaluar tarjetas
de crédito del mercado financiero peruano.

El MVP priorizará la utilidad, la calidad de los
datos, la simplicidad de uso y la viabilidad técnica.

## 2. Objetivo del MVP

Desarrollar y publicar una aplicación web funcional
que permita identificar tarjetas de crédito adecuadas
al perfil financiero del usuario mediante información
bancaria verificable y cálculos financieros explicables.

## 3. Alcance geográfico

- País: Perú.
- Moneda principal: Sol peruano (PEN).
- Idioma inicial: Español.
- Modalidad: Aplicación web.
- Acceso inicial: Gratuito y sin registro obligatorio.

## 4. Entidades bancarias iniciales

| ID | Entidad bancaria |
|---|---|
| BAN01 | Banco de Crédito del Perú (BCP) |
| BAN02 | Interbank |
| BAN03 | BBVA |
| BAN04 | Scotiabank |
| BAN05 | Banco Falabella |

Se establece como objetivo inicial registrar
25 tarjetas de crédito distribuidas entre las
cinco entidades seleccionadas.

La cantidad definitiva dependerá de la disponibilidad
y calidad de la información bancaria verificable.

## 5. Funcionalidades incluidas

### 5.1 Catálogo de tarjetas

Permitirá consultar los productos financieros
registrados en la plataforma.

Características:

- Listado de entidades bancarias.
- Listado de tarjetas vigentes.
- Búsqueda por nombre.
- Filtros por entidad bancaria.
- Filtros por tipo de beneficio.
- Filtros por membresía y costos conocidos.
- Visualización de requisitos.
- Consulta de fuentes y fechas de actualización.

Requerimientos asociados: RF01-RF07.

### 5.2 Comparador de tarjetas

Permitirá seleccionar hasta tres tarjetas
y evaluar sus características simultáneamente.

Variables de comparación:

- Entidad bancaria.
- Nombre comercial.
- Tipo de tarjeta.
- Marca de pago.
- Tasas publicadas.
- Membresía anual.
- Condiciones de exoneración.
- Comisiones aplicables.
- Beneficios y recompensas.
- Requisitos publicados.
- Fuente de información.

Requerimientos asociados: RF08-RF12.

### 5.3 Motor de recomendación

El sistema recopilará información voluntaria
del usuario mediante un cuestionario.

Variables iniciales:

- Rango de ingresos mensuales.
- Presupuesto mensual de consumo.
- Distribución de gastos por categoría.
- Preferencia de beneficios.
- Modalidad habitual de pago.

El algoritmo evaluará la compatibilidad con los
requisitos publicados, los costos conocidos y las
preferencias declaradas.

Se mostrarán hasta tres alternativas junto con
las razones de su clasificación.

Cuando falten datos esenciales, el sistema deberá
advertirlo y podrá abstenerse de recomendar.

Requerimientos asociados: RF13-RF21.

### 5.4 Simulador financiero

El simulador permitirá estimar el beneficio
financiero anual de una tarjeta.

Variables iniciales:

- Consumo mensual elegible.
- Consumo anual estimado.
- Cashback aplicable.
- Límites de recompensas.
- Membresía anual.
- Condiciones de exoneración.
- Otros costos conocidos.

El cálculo inicial utilizará la siguiente
estructura:

    Beneficio neto anual estimado =
    Cashback aprovechable
    - Membresía aplicable
    - Otros costos conocidos

La simulación principal estará orientada a
usuarios que realizan el pago total mensual.

Para usuarios que financian sus consumos, se
priorizará la comparación de costos publicados
y se advertirá que el MVP todavía no calcula
el costo exacto del financiamiento.

No se recomendarán productos basándose en un
beneficio neto incompleto presentado como definitivo.

La valoración monetaria de puntos, millas y
financiamiento en cuotas se incorporará en
versiones posteriores.

Requerimientos asociados: RF22-RF25.

### 5.5 Ingeniería de datos

Se implementará un proceso ETL:

1. Extracción o recopilación autorizada.
2. Limpieza de información.
3. Transformación y estandarización.
4. Validación de datos.
5. Carga en la base de datos.

Fuentes iniciales:

- Páginas oficiales de entidades bancarias.
- Tarifarios bancarios.
- Hojas resumen.
- Información pública de la SBS.

La recopilación inicial podrá realizarse de forma
manual o semiautomatizada para garantizar la
calidad de los registros.

La extracción automatizada dependerá de las
condiciones de acceso de cada fuente.

Requerimientos asociados: RF30-RF36.

### 5.6 Administración del catálogo

Se implementará un mecanismo de administración
con acceso restringido.

Operaciones:

- Registrar entidades bancarias.
- Registrar tarjetas.
- Actualizar condiciones financieras.
- Validar información.
- Desactivar productos descontinuados.

No será obligatorio desarrollar un panel
administrativo gráfico durante el MVP.

Las operaciones podrán realizarse mediante
una interfaz protegida, scripts controlados
o herramientas administrativas de base de datos.

Requerimientos asociados: RF40-RF44.

## 6. Funcionalidades excluidas del MVP

| Funcionalidad | Versión futura propuesta |
|---|---|
| Asistente Osaka AI | v0.3 |
| Simulador de compras en cuotas | v0.2 |
| Valoración de puntos y millas | v0.2 |
| Optimización de múltiples tarjetas | v0.4 |
| Registro de usuarios | v0.4 |
| Historial de simulaciones | v0.4 |
| Alertas de promociones | v0.5 |
| Dashboard de Business Intelligence | v0.5 |
| Automatización avanzada de fuentes | v0.2-v0.5 |
| Comparador de préstamos | Expansión futura |
| Comparador de cuentas de ahorro | Expansión futura |
| Módulo de inversiones | Expansión futura |

Las versiones propuestas son orientativas
y podrán modificarse según los resultados
del MVP.

## 7. Historias de usuario

### HU01. Consultar tarjetas

Como visitante, quiero consultar las tarjetas
disponibles de diferentes entidades bancarias
para conocer las alternativas del mercado.

### HU02. Filtrar productos

Como visitante, quiero filtrar las tarjetas
según mis preferencias para reducir el tiempo
de búsqueda.

### HU03. Comparar tarjetas

Como visitante, quiero comparar hasta tres
tarjetas para identificar sus diferencias
en costos, requisitos y beneficios.

### HU04. Completar mi perfil

Como visitante, quiero proporcionar información
aproximada sobre mis ingresos y gastos para
obtener recomendaciones personalizadas.

### HU05. Obtener recomendaciones

Como visitante, quiero conocer las tarjetas
que mejor se adaptan a mi perfil y comprender
las razones de cada recomendación.

### HU06. Simular beneficios

Como visitante, quiero estimar el beneficio
anual de una tarjeta para evaluar si sus
recompensas compensan sus costos.

### HU07. Verificar información

Como visitante, quiero consultar las fuentes
y fechas de actualización para comprobar
la procedencia de los datos.

### HU08. Administrar información

Como administrador, quiero registrar, validar
y actualizar productos financieros para
mantener la confiabilidad del catálogo.

## 8. Pantallas del MVP

| ID | Pantalla | Finalidad |
|---|---|---|
| UI01 | Inicio | Presentar la propuesta de valor. |
| UI02 | Catálogo | Consultar y filtrar tarjetas. |
| UI03 | Detalle de tarjeta | Visualizar características y fuentes. |
| UI04 | Comparador | Comparar productos seleccionados. |
| UI05 | Cuestionario | Recopilar el perfil financiero. |
| UI06 | Resultados | Mostrar recomendaciones explicables. |
| UI07 | Simulador | Estimar el beneficio financiero anual. |
| UI08 | Sobre Osakard | Explicar metodología y limitaciones. |

## 9. Flujo principal del usuario

El usuario ingresa a Osakard Finance y puede
explorar el catálogo o completar el cuestionario.

Después de completar su perfil, el sistema
evalúa las alternativas disponibles y muestra
las recomendaciones correspondientes.

El usuario puede consultar el detalle de cada
tarjeta, comparar alternativas y realizar
una simulación financiera.

Finalmente, podrá acceder a la página oficial
de la entidad bancaria para verificar las
condiciones y solicitar información adicional.

Osakard Finance no realizará solicitudes
crediticias directamente.

## 10. Arquitectura tecnológica preliminar

| Componente | Tecnología propuesta |
|---|---|
| Frontend | React y Tailwind CSS |
| Backend | Python y FastAPI |
| Base de datos | PostgreSQL |
| Base de datos administrada | Supabase |
| Procesamiento de datos | Pandas |
| Extracción permitida | BeautifulSoup / Scrapy |
| Control de versiones | Git y GitHub |
| Pruebas | Pytest |
| Documentación de API | OpenAPI |
| Automatización | GitHub Actions |
| Despliegue frontend | Vercel |
| Despliegue backend | Pendiente de evaluación |
| Contenedores | Docker |
| Simulación Cloud | LocalStack |

Las tecnologías serán evaluadas en la etapa
de arquitectura.

La infraestructura gratuita deberá verificarse
antes del despliegue definitivo.

## 11. Entregables

| ID | Entregable |
|---|---|
| ENT01 | Documentación del proyecto. |
| ENT02 | Modelo relacional de datos. |
| ENT03 | Catálogo bancario validado. |
| ENT04 | Pipeline ETL funcional. |
| ENT05 | API REST documentada. |
| ENT06 | Motor de recomendación. |
| ENT07 | Simulador financiero. |
| ENT08 | Aplicación web responsive. |
| ENT09 | Pruebas automatizadas. |
| ENT10 | Aplicación publicada y accesible. |
| ENT11 | Repositorio GitHub documentado. |

## 12. Criterios de éxito

| Indicador | Meta inicial |
|---|---|
| Entidades bancarias registradas | 5 |
| Tarjetas registradas | 25 |
| Productos con fuente identificable | 100% |
| Tarjetas comparables simultáneamente | Hasta 3 |
| Recomendaciones por consulta | Hasta 3 |
| Exactitud en casos de prueba financieros | 100% |
| Tiempo para completar el cuestionario | Menos de 3 minutos |
| Usuarios para pruebas de usabilidad | 10 |
| Valoraciones positivas de usabilidad | Al menos 80% |
| Presupuesto obligatorio | S/ 0 |

Las metas representan objetivos de validación,
no resultados obtenidos.

## 13. Definition of Done

Una funcionalidad se considerará terminada
cuando cumpla los siguientes criterios:

- Código implementado.
- Requerimiento asociado identificado.
- Criterios de aceptación verificados.
- Pruebas correspondientes ejecutadas.
- Documentación actualizada.
- Ausencia de errores críticos conocidos.
- Código versionado en GitHub.
- Credenciales y secretos protegidos.
- Validación de datos cuando corresponda.

El MVP estará terminado cuando las funcionalidades
obligatorias estén implementadas, integradas,
probadas y publicadas en un entorno accesible.

## 14. Restricciones

- Presupuesto objetivo de S/ 0.
- Uso de información bancaria autorizada.
- Ausencia de acceso a cuentas bancarias privadas.
- No almacenamiento de credenciales financieras.
- No utilización obligatoria de API de pago.
- Límites de capacidad de servicios gratuitos.
- Disponibilidad de datos verificables.

## 15. Riesgos iniciales

| ID | Riesgo | Estrategia de mitigación |
|---|---|---|
| R01 | Datos desactualizados | Registrar fechas y revisar fuentes. |
| R02 | Restricciones de extracción | Utilizar recopilación autorizada manual o semiautomática. |
| R03 | Datos financieros incompletos | Identificar valores desconocidos. |
| R04 | Errores de cálculo | Implementar pruebas automatizadas. |
| R05 | Costos inesperados de infraestructura | Revisar cuotas y límites gratuitos. |
| R06 | Crecimiento excesivo del alcance | Priorizar funcionalidades obligatorias. |
| R07 | Recomendaciones inadecuadas | Validar reglas, supuestos y resultados. |

## 16. Hipótesis de validación

Los consumidores podrán identificar alternativas
de tarjetas de crédito con mayor facilidad
mediante una plataforma que centralice datos,
compare condiciones y genere recomendaciones
personalizadas y explicables.

La hipótesis se evaluará mediante pruebas
funcionales y sesiones de usabilidad.

## 17. Conclusión

El MVP de Osakard Finance permitirá validar
la propuesta de valor mediante una aplicación
web funcional, utilizando información bancaria
verificable y herramientas de análisis financiero.

Las funcionalidades avanzadas se incorporarán
progresivamente después de validar la primera
versión.

---

Osakard Finance | Project Documentation
