
# 04. Especificación de requerimientos

| Información | Detalle |
|---|---|
| Proyecto | Osakard Finance |
| Fase | Investigación y planificación |
| Versión | 1.0 |
| Fecha | 30/11/2026 |
| Estado | Propuesta inicial |

## 1. Introducción

El presente documento establece los requerimientos
funcionales, no funcionales y reglas de negocio
de Osakard Finance.

Su finalidad es definir las capacidades del sistema,
establecer los criterios de calidad y orientar el
diseño, desarrollo y validación de la plataforma.

## 2. Alcance general

Osakard Finance será una plataforma web que permitirá
consultar, comparar y evaluar tarjetas de crédito
ofrecidas por entidades financieras del Perú.

El sistema integrará progresivamente herramientas
de recomendación personalizada, simulación financiera,
ingeniería de datos, automatización e inteligencia
artificial.

## 3. Actores del sistema

| ID | Actor | Descripción |
|---|---|---|
| ACT01 | Visitante | Usuario que consulta y compara tarjetas sin registrarse. |
| ACT02 | Usuario registrado | Usuario que guarda preferencias, tarjetas y simulaciones en versiones futuras. |
| ACT03 | Administrador | Responsable de gestionar y validar información bancaria. |
| ACT04 | Fuentes externas | Bancos, SBS y otras fuentes oficiales autorizadas. |
| ACT05 | Servicio de automatización | Componente encargado de ejecutar procesos de actualización de datos. |

## 4. Priorización de requerimientos

Se utilizará la metodología MoSCoW:

- M: Must Have - Imprescindible para el MVP.
- S: Should Have - Importante para versiones posteriores.
- C: Could Have - Funcionalidad complementaria.
- W: Won't Have - Fuera del alcance actual.

## 5. Requerimientos funcionales

### 5.1 Módulo de catálogo bancario

| ID | Requerimiento funcional | Prioridad |
|---|---|---|
| RF01 | Consultar el catálogo de entidades bancarias. | M |
| RF02 | Visualizar las tarjetas de crédito disponibles. | M |
| RF03 | Consultar las características detalladas de cada tarjeta. | M |
| RF04 | Filtrar tarjetas por entidad bancaria. | M |
| RF05 | Filtrar tarjetas por tipo de beneficio. | M |
| RF06 | Filtrar tarjetas por membresía y costos conocidos. | M |
| RF07 | Visualizar las fuentes y fechas de actualización. | M |

### 5.2 Módulo de comparación

| ID | Requerimiento funcional | Prioridad |
|---|---|---|
| RF08 | Comparar simultáneamente hasta tres tarjetas. | M |
| RF09 | Comparar tasas de interés publicadas. | M |
| RF10 | Comparar membresías y condiciones de exoneración. | M |
| RF11 | Comparar beneficios, recompensas y requisitos. | M |
| RF12 | Identificar información faltante o no verificada. | M |

### 5.3 Módulo de recomendación

| ID | Requerimiento funcional | Prioridad |
|---|---|---|
| RF13 | Solicitar el rango aproximado de ingresos del usuario. | M |
| RF14 | Registrar temporalmente el presupuesto mensual de consumo. | M |
| RF15 | Identificar los gastos por categoría de consumo. | M |
| RF16 | Identificar las preferencias de beneficios. | M |
| RF17 | Identificar la modalidad habitual de pago. | M |
| RF18 | Evaluar la compatibilidad con requisitos bancarios publicados. | M |
| RF19 | Generar una clasificación personalizada de tarjetas. | M |
| RF20 | Mostrar las tres alternativas mejor clasificadas, cuando existan. | M |
| RF21 | Explicar los motivos de cada recomendación. | M |

### 5.4 Módulo de simulación financiera

| ID | Requerimiento funcional | Prioridad |
|---|---|---|
| RF22 | Calcular el consumo anual estimado. | M |
| RF23 | Estimar el cashback anual aprovechable. | M |
| RF24 | Calcular los costos anuales conocidos de una tarjeta. | M |
| RF25 | Estimar el beneficio financiero neto anual. | M |
| RF26 | Simular el financiamiento de compras en cuotas. | S |
| RF27 | Estimar intereses y costos de financiamiento. | S |
| RF28 | Comparar diferentes escenarios de pago. | S |
| RF29 | Estimar el valor monetario de puntos y millas. | S |

### 5.5 Módulo de ingeniería de datos

| ID | Requerimiento funcional | Prioridad |
|---|---|---|
| RF30 | Incorporar información procedente de fuentes autorizadas. | M |
| RF31 | Limpiar y estandarizar los datos bancarios. | M |
| RF32 | Detectar registros duplicados. | M |
| RF33 | Validar los campos obligatorios. | M |
| RF34 | Registrar las fuentes de información. | M |
| RF35 | Registrar las fechas de consulta y actualización. | M |
| RF36 | Almacenar información en una base de datos relacional. | M |
| RF37 | Automatizar la extracción de datos permitida. | S |
| RF38 | Detectar cambios en las condiciones bancarias. | S |
| RF39 | Mantener un historial de modificaciones. | S |

### 5.6 Módulo de administración

| ID | Requerimiento funcional | Prioridad |
|---|---|---|
| RF40 | Permitir el acceso autorizado del administrador. | M |
| RF41 | Registrar nuevas entidades y tarjetas. | M |
| RF42 | Actualizar las condiciones de los productos. | M |
| RF43 | Validar los datos antes de su publicación. | M |
| RF44 | Desactivar productos que ya no estén disponibles. | M |
| RF45 | Consultar el historial de actualizaciones. | S |
| RF46 | Visualizar errores de los procesos de extracción. | S |

### 5.7 Módulo de inteligencia artificial - Osaka AI

| ID | Requerimiento funcional | Prioridad |
|---|---|---|
| RF47 | Responder consultas en lenguaje natural. | S |
| RF48 | Explicar conceptos financieros. | S |
| RF49 | Consultar documentación bancaria validada. | S |
| RF50 | Mostrar las fuentes utilizadas en sus respuestas. | S |
| RF51 | Reconocer cuando no dispone de información suficiente. | S |
| RF52 | Integrar los resultados del motor financiero. | S |

### 5.8 Módulo de optimización financiera

| ID | Requerimiento funcional | Prioridad |
|---|---|---|
| RF53 | Registrar las tarjetas que posee el usuario. | C |
| RF54 | Evaluar los costos de las tarjetas actuales. | C |
| RF55 | Comparar tarjetas actuales con nuevas alternativas. | C |
| RF56 | Recomendar combinaciones de tarjetas. | C |
| RF57 | Identificar oportunidades de reducción de costos. | C |

### 5.9 Módulo de usuarios

| ID | Requerimiento funcional | Prioridad |
|---|---|---|
| RF58 | Registrar una cuenta de usuario. | C |
| RF59 | Iniciar y cerrar sesión. | C |
| RF60 | Guardar preferencias financieras. | C |
| RF61 | Guardar simulaciones realizadas. | C |
| RF62 | Permitir eliminar la cuenta y sus datos. | C |

### 5.10 Módulo de Business Intelligence

| ID | Requerimiento funcional | Prioridad |
|---|---|---|
| RF63 | Visualizar indicadores del mercado bancario. | C |
| RF64 | Analizar la evolución histórica de tasas. | C |
| RF65 | Analizar los costos por entidad bancaria. | C |
| RF66 | Visualizar la distribución de tipos de tarjetas. | C |
| RF67 | Generar reportes de calidad de datos. | C |

## 6. Requerimientos no funcionales

### 6.1 Rendimiento

| ID | Requerimiento no funcional | Prioridad |
|---|---|---|
| RNF01 | El 95% de las consultas comunes a la API deberá responder en menos de 2 segundos bajo una carga inicial de prueba. | M |
| RNF02 | El motor de recomendación deberá generar resultados en menos de 3 segundos bajo la misma carga de prueba. | M |
| RNF03 | El sistema deberá soportar inicialmente 20 usuarios concurrentes en un entorno de prueba definido. | S |

### 6.2 Seguridad y privacidad

| ID | Requerimiento no funcional | Prioridad |
|---|---|---|
| RNF04 | Utilizar HTTPS en el entorno público. | M |
| RNF05 | Validar las entradas proporcionadas por los usuarios. | M |
| RNF06 | Proteger las credenciales mediante variables de entorno. | M |
| RNF07 | No almacenar números de tarjetas, CVV ni credenciales bancarias. | M |
| RNF08 | Restringir el acceso a las funciones administrativas. | M |
| RNF09 | Evitar el almacenamiento innecesario de información personal. | M |
| RNF10 | No publicar secretos ni credenciales en GitHub. | M |

### 6.3 Usabilidad y accesibilidad

| ID | Requerimiento no funcional | Prioridad |
|---|---|---|
| RNF11 | Proporcionar una interfaz adaptable a celulares, tablets y computadoras. | M |
| RNF12 | Utilizar terminología financiera comprensible. | M |
| RNF13 | Permitir obtener recomendaciones sin necesidad de registrarse. | M |
| RNF14 | Presentar mensajes de error claros. | M |
| RNF15 | Incorporar navegación mediante teclado y contraste visual adecuado. | M |

### 6.4 Calidad de datos

| ID | Requerimiento no funcional | Prioridad |
|---|---|---|
| RNF16 | El 100% de los productos publicados deberá contar con una fuente identificable. | M |
| RNF17 | Registrar la fecha de consulta de los datos financieros. | M |
| RNF18 | Identificar explícitamente los valores desconocidos. | M |
| RNF19 | Mostrar advertencias sobre información potencialmente desactualizada. | M |
| RNF20 | Garantizar la exactitud de los resultados frente a los casos de prueba aprobados. | M |

### 6.5 Mantenibilidad y escalabilidad

| ID | Requerimiento no funcional | Prioridad |
|---|---|---|
| RNF21 | Utilizar una arquitectura modular. | M |
| RNF22 | Mantener el código fuente versionado en GitHub. | M |
| RNF23 | Documentar las API mediante OpenAPI. | M |
| RNF24 | Implementar pruebas automatizadas para los cálculos financieros. | M |
| RNF25 | Separar la interfaz, lógica financiera y persistencia. | M |
| RNF26 | Facilitar la incorporación de nuevas entidades bancarias. | M |
| RNF27 | Automatizar la ejecución de pruebas mediante CI/CD. | S |

### 6.6 Restricciones económicas

| ID | Requerimiento no funcional | Prioridad |
|---|---|---|
| RNF28 | Priorizar herramientas gratuitas y de código abierto. | M |
| RNF29 | Evitar dependencias obligatorias de API de pago. | M |
| RNF30 | Mantener un presupuesto objetivo de S/ 0 durante el MVP. | M |
| RNF31 | Evaluar los límites de los servicios gratuitos antes del despliegue. | M |

Las metas de rendimiento y capacidad son preliminares.
Deberán validarse en el entorno de despliegue seleccionado.

## 7. Reglas de negocio

| ID | Regla de negocio |
|---|---|
| RN01 | Las recomendaciones no garantizan la aprobación de una tarjeta. |
| RN02 | Los requisitos bancarios deberán proceder de fuentes identificables. |
| RN03 | No se deberá inventar información financiera faltante. |
| RN04 | Un valor desconocido no deberá interpretarse como cero. |
| RN05 | Las tasas referenciales deberán diferenciarse de las tasas personalizadas. |
| RN06 | La membresía deberá evaluarse considerando sus condiciones de exoneración. |
| RN07 | El cashback deberá considerar límites, exclusiones y categorías elegibles. |
| RN08 | Los puntos y millas deberán valorarse mediante supuestos explícitos. |
| RN09 | Los beneficios no deberán contabilizarse más de una vez. |
| RN10 | El sistema no deberá incentivar consumos innecesarios para obtener recompensas. |
| RN11 | Los costos financieros deberán tener prioridad cuando el usuario financie sus consumos. |
| RN12 | Las recomendaciones deberán explicar sus criterios y limitaciones. |
| RN13 | Los acuerdos comerciales no deberán alterar la clasificación de tarjetas. |
| RN14 | La información no validada no deberá publicarse como confirmada. |
| RN15 | Los cálculos financieros deberán realizarse mediante reglas deterministas. |
| RN16 | Osaka AI no deberá inventar tasas, costos ni condiciones bancarias. |
| RN17 | Los resultados tendrán carácter informativo y estimado. |
| RN18 | La extracción automatizada deberá respetar las condiciones de acceso de cada fuente. |
| RN19 | Los productos descontinuados no deberán aparecer como alternativas vigentes. |
| RN20 | Cuando falten datos esenciales, el sistema deberá indicar que no puede emitir una recomendación confiable. |

## 8. Casos de uso principales

| ID | Caso de uso | Actor principal | Requerimientos asociados |
|---|---|---|---|
| CU01 | Consultar catálogo bancario | Visitante | RF01-RF07 |
| CU02 | Comparar tarjetas de crédito | Visitante | RF08-RF12 |
| CU03 | Completar perfil financiero | Visitante | RF13-RF17 |
| CU04 | Obtener recomendaciones | Visitante | RF18-RF21 |
| CU05 | Estimar beneficio financiero anual | Visitante | RF22-RF25 |
| CU06 | Simular compras financiadas | Visitante | RF26-RF29 |
| CU07 | Procesar información bancaria | Administrador / Servicio de automatización | RF30-RF39 |
| CU08 | Administrar catálogo de productos | Administrador | RF40-RF46 |
| CU09 | Consultar Osaka AI | Visitante | RF47-RF52 |
| CU10 | Optimizar tarjetas actuales | Usuario | RF53-RF57 |
| CU11 | Gestionar cuenta y preferencias | Usuario registrado | RF58-RF62 |
| CU12 | Consultar dashboard financiero | Administrador | RF63-RF67 |

## 9. Criterios de aceptación iniciales

### CA01. Consulta de tarjetas

Dado que el usuario ingresa al catálogo,
cuando selecciona una entidad bancaria,
entonces el sistema muestra las tarjetas
vigentes asociadas a dicha entidad.

### CA02. Comparación

Dado que el usuario selecciona tres tarjetas,
cuando solicita compararlas,
entonces el sistema presenta sus costos,
beneficios, requisitos y fuentes disponibles.

### CA03. Recomendación personalizada

Dado que el usuario completa su perfil,
cuando solicita una recomendación,
entonces el sistema evalúa las alternativas
compatibles y explica su clasificación.

### CA04. Simulación financiera

Dado que una tarjeta hipotética ofrece 1%
de cashback sin límites ni exclusiones y
no tiene membresía ni otros costos,

cuando el usuario declara un consumo mensual
elegible de S/ 500 con pago total,

entonces el beneficio anual estimado
deberá ser S/ 60.

### CA05. Información incompleta

Dado que una tarjeta no cuenta con información
verificada sobre su membresía,

cuando el usuario consulta sus costos,

entonces el sistema deberá mostrar
"Información no disponible" y evitar
interpretar dicho costo como cero.

### CA06. Trazabilidad

Dado que una tarjeta está publicada,
cuando el usuario consulta sus características,
entonces el sistema muestra la fuente
y la fecha de consulta correspondiente.

### CA07. Seguridad administrativa

Dado que un visitante no está autorizado,
cuando intenta modificar un producto bancario,
entonces el sistema rechaza la operación.

## 10. Funcionalidades fuera del alcance

Las siguientes funcionalidades no formarán parte
del alcance actual:

- Emisión directa de tarjetas de crédito.
- Aprobación de solicitudes crediticias.
- Transferencias bancarias.
- Procesamiento de pagos.
- Acceso a cuentas bancarias personales.
- Almacenamiento de números de tarjetas y CVV.
- Consulta directa de historiales crediticios privados.
- Solicitud automatizada de créditos.
- Gestión de inversiones reales.
- Intermediación financiera.

## 11. Dependencias y restricciones

- Disponibilidad de información bancaria pública.
- Condiciones de acceso a fuentes externas.
- Calidad y actualización de los datos.
- Límites de infraestructura gratuita.
- Disponibilidad de recursos computacionales.
- Validación de los modelos financieros.
- Cumplimiento de la normativa aplicable.

## 12. Gestión de cambios

Cada modificación de los requerimientos deberá
registrarse mediante GitHub Issues o mediante
una actualización versionada de este documento.

Los requerimientos podrán modificarse según:

- Resultados de investigación de usuarios.
- Pruebas de usabilidad.
- Disponibilidad de datos bancarios.
- Restricciones técnicas.
- Retroalimentación sobre el MVP.

## 13. Control de versiones

| Versión | Fecha | Descripción |
|---|---|---|
| 1.0 | 30/11/2026 | Definición inicial de requerimientos. |

---

Osakard Finance | Project Documentation
