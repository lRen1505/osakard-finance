# B2 · Catálogo bancario y ETL

## Alcance de la captura

El [lote del 16 de diciembre de 2026](../data/catalog/2026-12-16.json) es una transcripción manual de observaciones públicas. La fecha identifica la recopilación del lote en hora de Perú, no la entrada en vigor de un contrato. Las páginas pueden cambiar. No se automatizaron descargas ni se copiaron documentos completos.

| Entidad y evidencia | Productos | Información observada |
|---|---:|---|
| [BCP](https://www.viabcp.com/tarjetas/tarjetas-credito) | 7 | Qore y LATAM Pass, membresía en PEN y consumo mensual |
| [Interbank](https://interbank.pe/tarjetas/tarjetas-credito) | 6 | American Express, membresía en PEN y consumo mensual |
| [BBVA](https://www.bbva.pe/content/dam/public-web/peru/documents/personas/tarjetas/tarjeta-de-credito/membresia-bbva.pdf) | 4 | Pauta de membresía, página 5, importes en PEN |
| [Scotiabank](https://www.scotiabank.com.pe/blog/tarjetas/tarjetas-de-credito/membresia-tarjeta-credito) | 5 | Tabla educativa de Scotia Puntos en USD, pendiente de confirmar con tarifario |
| [Banco Falabella](https://www.bancofalabella.pe/tarjetas-credito-cmr) | 3 | CMR Visa, membresía en PEN y consumo mensual durante los 12 meses previos |

Se conservan 25 membresías y 16 umbrales mensuales. No se convierten divisas ni se calculan exoneraciones automáticamente. Antes de aprobar, contrastar cada producto con el tarifario y hoja resumen vigentes, disponibilidad, moneda, excepciones y periodo de evaluación. Verificar especialmente que la fila agrupada Bfree corresponda a Visa y que la tabla de Scotiabank siga vigente. No interpretar ausencia de tasas, seguros, requisitos o recompensas como costo cero. Este lote no basta para clasificar por costo total.

## Reproducción sin credenciales

Desde la raíz, con las dependencias del proyecto, validar primero el archivo y después la carga transaccional en SQLite.

```powershell
python -m pipelines.catalog
python -m pytest backend/tests/unit/test_catalog.py backend/tests/integration/test_catalog_load.py -W error
```

La validación espera cinco bancos, al menos 25 productos y cero duplicados o rechazos. La prueba de integración prepara bancos de prueba, carga dos veces, verifica historial e invisibilidad y revierte la sesión. No escribe en Supabase.

## Contrato y operación interna

1. Conservar cada lote como lista JSON UTF-8. Usar decimales como cadenas con punto, hasta dos decimales, fecha con zona, entidad, red, nombre, moneda, URL y localizador. Solo se admiten las URL revisadas en `SOURCES`. Corregir mediante una captura posterior, conservando el archivo anterior.
2. `extract(bytes)` normaliza Unicode, espacios y decimales. Agrupa por banco y slug. Conserva la observación idéntica más reciente del lote y rechaza todos los registros de una clave contradictoria. La huella SHA-256 representa la transcripción normalizada sin fecha. No acredita la integridad de la página original.
3. Un operador autorizado proporciona la sesión SQLAlchemy dentro de una transacción a `load_catalog(session, payload)`. Requiere bancos activos previamente registrados. El bloqueo por banco serializa cargas en PostgreSQL. Las filas sin cambios se contabilizan aparte. Una observación distinta posterior crea una versión pendiente y conserva la anterior. La macrotransacción pertenece al llamador. Un error técnico revierte el lote al punto de restauración. Las incidencias de validación quedan asociadas a la ejecución sin copiar el contenido rechazado.
4. Inspeccionar `etl_runs`, sus incidencias y el contenido de la versión. Solo un operador con acceso al proceso y a la base puede invocar `review_capture(session, version_id, expected_digest=..., approve=...)` o `deactivate_card(session, card_id)`. La huella se obtiene de la transcripción revisada. No existe ruta HTTP administrativa. El control depende de permisos del entorno y la base. Falta separar roles definitivos en producción. Toda escritura real exige autorización.
5. Una aprobación publica y activa la tarjeta. El rechazo no sustituye una versión visible. La desactivación conserva el historial. Nunca aprobar automáticamente el lote por superar validaciones estructurales.

## Integración futura

La entrada son bytes y la salida operacional es una ejecución ETL. Un adaptador futuro podría leer un objeto versionado de S3 al recibir en SQS su clave y versión, ejecutar la transformación desde Lambda y confirmar el mensaje tras el commit. Los reintentos no deben duplicar condiciones. La entrega exactamente una vez y el registro de fallos de infraestructura requieren controles adicionales. No se han provisionado servicios, colas ni recursos de MiniStack.
