
# 01. Identificación del problema

| Información | Detalle |
|---|---|
| Proyecto | Osakard Finance |
| Fase | Investigación y planificación |
| Versión | 1.0 |
| Fecha | 26/11/2026 |
| Estado | En validación |

## 1. Contexto

El mercado financiero peruano cuenta con diversas entidades
bancarias que ofrecen tarjetas de crédito con diferentes
tasas de interés, comisiones, membresías, requisitos y
programas de recompensas.

La diversidad de productos y condiciones puede dificultar
la identificación de una tarjeta que se adapte a las
necesidades y hábitos de consumo de cada persona.

Según la Encuesta de Capacidades Financieras 2026,
realizada por la SBS y CAF:

- El 22% de los peruanos alcanza un nivel alto de
  capacidades financieras.
- Solo el 22% puede calcular una tasa de interés simple.
- El 31% alcanza un nivel alto de capacidades financieras
  digitales.
- El 39% podría afrontar un gasto imprevisto equivalente
  a un mes de ingresos.

Estos resultados evidencian la importancia de desarrollar
herramientas que faciliten la comprensión de los productos
financieros y promuevan decisiones informadas.

## 2. Problema principal

Dificultad de los consumidores peruanos para identificar
y seleccionar tarjetas de crédito que se adapten a su
perfil financiero, considerando sus costos, beneficios,
hábitos de consumo y capacidad de pago.

Esta problemática constituye una hipótesis inicial que
deberá validarse mediante investigación de usuarios.

## 3. Causas identificadas

| ID | Causa potencial | Descripción |
|---|---|---|
| C01 | Información dispersa | Las condiciones de los productos se encuentran en diferentes fuentes bancarias. |
| C02 | Complejidad financiera | Dificultad para comprender tasas, comisiones y condiciones contractuales. |
| C03 | Personalización insuficiente | Las comparaciones generales pueden no considerar todas las necesidades individuales. |
| C04 | Variabilidad de condiciones | Los costos y beneficios pueden cambiar con el tiempo. |
| C05 | Evaluación de recompensas | Dificultad para estimar el valor real de los puntos, millas y descuentos. |
| C06 | Simulación financiera | Dificultad para anticipar el costo de las compras financiadas. |

## 4. Consecuencias potenciales

- Selección de productos financieros poco adecuados.
- Pago de membresías que podrían evitarse.
- Aprovechamiento insuficiente de los beneficios.
- Costos financieros superiores a los esperados.
- Mayor tiempo dedicado a comparar alternativas.
- Riesgo de sobreendeudamiento.

## 5. Árbol de problemas

```mermaid
flowchart BT
    C1["Información dispersa"] --> P
    C2["Complejidad financiera"] --> P
    C3["Personalización insuficiente"] --> P
    C4["Condiciones variables"] --> P

    P["Dificultad para elegir una tarjeta de crédito adecuada"]

    P --> E1["Costos financieros innecesarios"]
    P --> E2["Beneficios desaprovechados"]
    P --> E3["Decisiones poco informadas"]
    P --> E4["Riesgo de sobreendeudamiento"]
```

## 6. Público objetivo

### 6.1 Usuarios principales

- Personas que buscan su primera tarjeta de crédito.
- Jóvenes universitarios y profesionales.
- Trabajadores dependientes e independientes.
- Personas que desean cambiar su tarjeta actual.
- Consumidores interesados en reducir costos financieros.

### 6.2 Usuarios secundarios

- Personas que poseen múltiples tarjetas de crédito.
- Usuarios interesados en cashback, puntos y millas.
- Personas interesadas en educación financiera.

## 7. Justificación del proyecto

Osakard Finance propone centralizar información bancaria
y transformarla en recomendaciones comprensibles,
personalizadas y sustentadas en datos.

El proyecto busca contribuir a una mejor toma de
decisiones mediante la integración de ingeniería de
datos, automatización, análisis financiero e
inteligencia artificial.

La plataforma priorizará la transparencia de los costos,
la trazabilidad de las fuentes y el uso responsable
del crédito.

## 8. Objetivo general

Desarrollar una plataforma tecnológica que facilite
la comparación y selección de tarjetas de crédito
del mercado peruano mediante recomendaciones
personalizadas y simulaciones financieras.

## 9. Objetivos específicos

- Centralizar información pública de productos bancarios.
- Estandarizar los datos de diferentes entidades.
- Desarrollar un motor de recomendación personalizado.
- Implementar simuladores de costos y beneficios.
- Automatizar progresivamente la actualización de datos.
- Incorporar herramientas de educación financiera.
- Proporcionar recomendaciones explicables y verificables.

## 10. Pregunta de investigación

¿Cómo podemos facilitar la selección de tarjetas de
crédito en el mercado peruano mediante el análisis
de datos, la automatización y las recomendaciones
personalizadas?

## 11. Validación pendiente

Las causas y consecuencias planteadas serán evaluadas
mediante:

- Encuestas a potenciales usuarios.
- Entrevistas exploratorias.
- Análisis de plataformas competidoras.
- Revisión de condiciones bancarias oficiales.
- Pruebas de usabilidad del MVP.

## 12. Referencias

1. SBS y CAF (2026). Encuesta de Capacidades
   Financieras 2026.
   [Consultar publicación](https://www.sbs.gob.pe/noticia/detallenoticia/idnoticia/4016)

2. SBS. Compara costos de créditos.
   [Consultar fuente](https://www.sbs.gob.pe/usuarios/informate-y-compara/compara-productos-financieros/compara-costos-de-creditos)

3. SBS. Aprende sobre créditos.
   [Consultar fuente](https://www.sbs.gob.pe/usuarios/aprende-con-la-sbs/aprende-sobre-creditos)

4. SBS. La tarjeta de crédito.
   [Consultar fuente](https://www.sbs.gob.pe/usuarios/aprende-con-la-sbs/la-tarjeta-de-credito)

---

Osakard Finance | Project Documentation
