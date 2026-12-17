# B5 · Recomendaciones explicables

## Consulta

`POST /api/v1/recommendations` utiliza el perfil mensual de [B4](10-annual-simulation.md) sin identificador de tarjeta. Añade un intervalo de ingresos mensuales en PEN, edad opcional y preferencias sin duplicados. Los gastos de las categorías forman el presupuesto mensual elegible. Ejemplo hipotético:

```json
{
  "income_min": "1800.00",
  "income_max": "2200.00",
  "payment_mode": "full",
  "currency": "PEN",
  "monthly_spending": [{"amount": "500.00"}],
  "monthly_transactions": 6,
  "preferences": ["cashback", "no_membership"]
}
```

Se admiten también `points`, `miles` y `discount`. Usar cantidades decimales como cadenas. La edad se indica en años enteros. Una categoría inexistente o inactiva produce 400. Un perfil mal formado, campos extra, preferencias repetidas o límites de ingresos invertidos producen 422.

## Selección y orden

1. Consultar todas las publicaciones visibles con el mismo instante de referencia. Las tarjetas inactivas, vencidas, futuras o pendientes quedan fuera. B5 exige ambos extremos de vigencia y descarta observaciones o fuentes con más de 90 días de antigüedad. Es un filtro preventivo, no una promesa de vigencia futura.
2. Exigir un ingreso mínimo mensual publicado en PEN y contrastarlo con el límite inferior declarado. Si solo el extremo superior alcanza el umbral, la compatibilidad queda indeterminada. Verificar la edad si se exige. Los requisitos de empleo, documentación y otros criterios sin comprobación estructurada excluyen el producto. La evaluación crediticia corresponde al banco.
3. Aplicar el simulador de B4 sin guardar el perfil. Excluir resultados incompletos o negativos. Para pago financiado, abstenerse y remitir a las tasas y costos del comparador. No se incentiva incrementar el gasto para alcanzar una exoneración.
4. Ordenar por beneficio neto anual estimado descendente. En empate, priorizar más preferencias coincidentes, luego menor costo anual y finalmente menor identificador. Las preferencias tienen igual peso entre sí. Una membresía exonerada no equivale a una membresía base gratuita. Cashback exige devolución positiva. Los demás beneficios indican presencia publicada, sin garantía de aprovechamiento ni conversión a dinero.
5. Devolver como máximo tres alternativas con su posición, motivos, coincidencias, simulación, advertencias y fuentes. La respuesta contiene el aviso de que el banco decide la aprobación.

## Interpretación y privacidad

HTTP 200 puede indicar `ranked` o `abstained`. La abstención devuelve una lista vacía. `exclusions` cuenta el primer motivo de exclusión por publicación evaluada. `notices` explica también los casos sin catálogo visible o con financiamiento. No se rellenan posiciones con tarjetas incompatibles. Un catálogo sin condiciones verificadas puede producir cero recomendaciones.

El perfil se procesa durante la solicitud. El servicio no lo persiste ni lo registra en logs. La respuesta contiene estimaciones derivadas del presupuesto y usa `Cache-Control: no-store`. Los clientes deben evitar registrar solicitudes y respuestas. El motor no consulta historiales crediticios ni estima probabilidades de aprobación.

## Pruebas locales

```powershell
python -m pytest backend/tests/unit/test_recommendation_rules.py backend/tests/integration/test_recommendations.py -W error
```

Los productos de prueba son ficticios. Las pruebas de integración verifican orden, desempates, límite de tres, exclusiones, equivalencia con el simulador y ausencia de operaciones de escritura.
