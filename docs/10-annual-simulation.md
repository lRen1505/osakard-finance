# B4 · Simulador anual

## Contrato

`POST /api/v1/simulations/annual` recibe un perfil transitorio. Elegir el identificador de una publicación visible del catálogo. Ejemplo de solicitud con gasto hipotético, sin afirmar que la tarjeta 1 esté publicada.

```json
{
  "card_id": 1,
  "payment_mode": "full",
  "currency": "PEN",
  "monthly_spending": [{"amount": "500.00"}],
  "monthly_transactions": 4
}
```

Cada línea contiene una cantidad decimal como cadena con hasta dos decimales y, opcionalmente, un `category_id` activo. Se admite una línea sin clasificar. No repetir categorías ni sumar un total que incluya las demás líneas. Enviar de una a cien líneas. El número de compras elegibles es opcional. El perfil no se guarda ni se registra en los logs del servicio.

La respuesta incluye `product` con versión, condiciones, fechas y evidencia, las confirmaciones de revisión, los supuestos y `estimate`. Los importes se serializan como cadenas decimales. `null` indica un cálculo no disponible. Una categoría desconocida o inactiva devuelve 400, una publicación no visible devuelve 404 y un perfil mal formado devuelve 422.

## Control de evidencia

La revisión `f832ad1c2470` incorpora dos indicadores internos desactivados por defecto. No se reciben desde el cliente. Tampoco se activan al ejecutar el ETL. Solo un revisor autorizado puede confirmarlos con `CardVersionService.review` sobre una versión pendiente antes de publicarla. Una corrección requiere otra versión. Conservar las fuentes de cada condición y verificar las reglas contra los documentos originales.

- `fees_verified` confirma que se revisaron todos los cargos y exoneraciones aplicables al escenario de pago total en PEN. Una membresía gratuita exige importe cero explícito. Solo con cobertura confirmada se interpreta la ausencia de otros cargos como ausencia verificada.
- `cashback_verified` confirma que se revisaron todos los programas aplicables, exclusiones, unidades, moneda de los topes y ausencia de límites compartidos. Una lista sin cashback solo representa ausencia verificada cuando este indicador está activo.

Dejar el indicador desactivado si hay dudas. Las 25 observaciones de B2 por sí solas no acreditan cobertura. Los estados de publicación y revisión financiera tienen fines distintos.

## Cálculo

La revisión `78a24bc35ef1` añade `no_waiver_verified` por comisión. Para activarlo, el revisor debe comprobar que la fuente citada excluye expresamente la exoneración y registrar la página o sección en `source_locator`. La base impide combinar esa confirmación con reglas. El ETL deja el indicador desactivado.

Para una comisión fija positiva en PEN sin reglas, únicamente esa confirmación permite estimar el cargo íntegro. Mientras falte, se conserva el importe base en las condiciones del producto y el cargo aplicable y el beneficio neto quedan indeterminados. El ranking excluye la estimación incompleta. Una base verificada de cero conserva el cargo cero.

La migración conserva las filas y deja las confirmaciones anteriores en falso. Una reversión conserva las comisiones, los localizadores y las reglas, pero elimina el indicador. Tras una nueva actualización se requiere volver a acreditar cada confirmación.

Se repite el gasto elegible mensual durante doce meses. Se mantienen constantes las reglas visibles en la fecha de consulta. El resultado es una estimación informativa, sin garantía de vigencia futura.

1. Multiplicar el gasto elegible por la tasa en puntos porcentuales y dividir entre 100. Solo se procesan reglas automáticas `cashback` con unidad `percentage`. Los alcances `all`, `specific` y `excluded` representan todas las categorías, una selección o su complemento. No se suman bases superpuestas. Si falta clasificar gasto positivo para una regla por categorías, el cashback queda indeterminado.
2. Con `cap_period=monthly`, aplicar el tope antes de multiplicar por doce. Con `annual`, aplicarlo después. La ausencia confirmada de tope se indica mediante `unlimited` sin importe. Las exclusiones o condiciones en texto libre requieren revisión. No se monetizan puntos ni millas.
3. Evaluar una sola regla automática por cargo. Se admiten mínimos mensuales o anuales de consumo o transacciones, y compra recurrente mensual por número de operaciones. Se acepta igualdad con el umbral. No asumir que varias reglas se combinan mediante una condición lógica concreta.
4. Restar al cashback la membresía anual aplicable y los otros cargos fijos mensuales o anuales en PEN. Cargos variables, monedas distintas, datos incompletos o reglas ambiguas impiden calcular el neto. Puede haber un resultado negativo.
5. Usar `Decimal` con precisión 40 y redondear el cashback anual agregado al céntimo con `ROUND_HALF_UP`. El redondeo individual de cada compra puede producir diferencias en la liquidación bancaria.

Con `financed` se informa el consumo anual, las condiciones publicadas y la advertencia `financing_not_modeled`. Los importes de costos, devoluciones y neto quedan sin estimar. No se calculan intereses de cuotas ni se recomiendan productos.

## Verificación

`python -m scripts.verify_database_roles` reproduce el ensayo con dos transacciones en PostgreSQL 16 desechable. Comprueba el bloqueo efectivo, la violación de clave foránea del segundo escritor y el estado persistido en ambos órdenes. También comprueba la lectura del indicador y las denegaciones de escritura con los logins de API y ETL.

El caso hipotético CA04 usa 500 soles mensuales, 1 % sin límites ni exclusiones, membresía cero y ausencia confirmada de otros cargos. El resultado es 60 soles anuales. Reproducir las pruebas aisladas desde la raíz.

```powershell
python -m pytest backend/tests/unit/test_annual_calculator.py backend/tests/integration/test_annual_simulation.py -W error
```
