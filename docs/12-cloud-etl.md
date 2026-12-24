# ETL local por eventos

## Propiedad del laboratorio

El desarrollador opera MiniStack y conserva el estado exclusivamente en `C:\Users\yusuk\osakard-cloud-lab\terraform`. La [copia](../infrastructure/terraform/local) conserva seis archivos Terraform, el manejador de diagnóstico original y el lockfile. Las credenciales de ejemplo del proveedor son ficticias. Los estados, respaldos, planes, ZIP, variables privadas y directorios de proveedores quedan fuera de Git. No ejecutar `init`, `apply`, `import` ni `destroy` desde la copia. No copiar el estado ni reutilizar planes anteriores.

El laboratorio original empaqueta solo `lambda/lambda_function.py`. Ese manejador registra eventos y no incluye el ETL. La copia conserva ese comportamiento deliberadamente. El paquete nuevo usa `pipelines.cloud.worker.lambda_handler` y se entrega por separado. El desarrollador decide si lo despliega en el directorio propietario. Nunca mantener dos estados para los mismos recursos.

## Recorrido y límites

1. El bucket `osakard-raw-local` notifica creaciones bajo `incoming/` a `osakard-etl-local`. El mapping existente entrega un mensaje SQS por invocación. El adaptador procesa la envoltura SQS y los registros S3 anidados. Ignora la notificación de prueba de S3.
2. En este ensayo solo se admiten nombres JSON simples bajo `incoming/fixtures/`, de hasta 1 MiB. Se exige la cuenta local de ceros, región `us-east-1`, ARN de cola exacto y ETag. Verificar primero el formato de eventos del emulador. No subir otros objetos a `incoming/` mientras esté activo este manejador. Una notificación inesperada falla deliberadamente.
3. Botocore solo firma la lectura con valores ficticios. HTTP directo al puerto 4566, sin redirecciones ni perfiles AWS. Se usa `If-Match` y se contrasta el ETag devuelto. Se comprueba el tamaño si está informado. Usar claves inmutables. El rol existente solo concede lectura de la versión actual, por lo que un objeto reemplazado no se recupera por versión.
4. El proceso usa únicamente `osakard_test` en el puerto 55432. El modo `host` fija 127.0.0.1. El modo `docker` exige que `host.docker.internal` resuelva a una IPv4 privada. El adaptador rechaza variables heredadas de libpq. No lee el archivo de entorno de la API. El rol administrador local es exclusivamente de ensayo. No usar este transporte sin TLS fuera del laboratorio.
5. La entrada ficticia acepta solo `fixture-bank` y `https://example.invalid/catalog`. Reutiliza normalización, validaciones, deduplicación y persistencia de B2. El catálogo bancario no está en el ZIP. Las tarjetas nuevas quedan inactivas y las versiones pendientes. El trabajador no incluye el módulo administrativo. No aprobar registros de prueba.
6. Una transacción por objeto toma un bloqueo asesor PostgreSQL sobre la identidad de bucket, clave y ETag. Una repetición de esa identidad recupera la ejecución anterior. Otra clave con el mismo contenido pasa por la deduplicación de B2. Esta garantía presupone el mismo trabajador, aislamiento READ COMMITTED y conservación de `etl_runs`. No garantiza entrega única de SQS.
7. `execution_notes` conserva clave, bucket, ETag, SHA-256 del objeto y resumen. La huella de cada fuente sigue representando sus campos normalizados. No usar nombres con datos personales. El registro de la función solo emite ID, estado y repetición. Un rechazo de negocio queda registrado con incidencias y se confirma. Corregirlo en una clave nueva. Un error técnico o JSON ilegible provoca excepción y reintento del lote. La copia no define cola de mensajes fallidos. Vigilar reintentos y no purgar la cola.

## Despliegue manual por el desarrollador

Para el laboratorio ya desplegado, seguir la [guía de cambio de ejecutor](13-ministack-runtime.md). Los pasos siguientes corresponden a la instalación inicial.

1. Confirmar desde el entorno donde ejecutará Python que MiniStack y PostgreSQL son alcanzables en los puertos indicados. El loopback de un contenedor puede diferir del host Windows. Si la red privada no permite ambas conexiones, detenerse y revisar el laboratorio. No exponer puertos públicamente ni recurrir a servicios reales.
2. En la raíz del repositorio con Python 3.11, ejecutar `python -m pipelines.cloud.package`. El proceso instala dependencias en un directorio temporal y crea `.lambda-build/cloud-etl.zip` para Linux x86_64. En Linux x86_64 con Python 3.11 ejecutar también `python -m pipelines.cloud.check_package`. No ejecutar la comprobación de binarios Linux en Windows. CI hace ambas operaciones sin publicar el ZIP.
3. Solo en el laboratorio propietario, preparar el cambio de la función existente `osakard-etl-test`. Apuntar `filename` al ZIP generado, usar `filebase64sha256` del mismo archivo y handler `pipelines.cloud.worker.lambda_handler`. Evitar que `archive_file` sobrescriba ese paquete. Conservar Python 3.11, arquitectura x86_64, rol y mapping. No cambiar el bucket o la cola. Revisar el tiempo y memoria observados durante el arranque en frío.
4. Proporcionar `OSAKARD_LOCAL_MODE` según la red y `OSAKARD_TEST_PASSWORD` solo al proceso del laboratorio por un mecanismo privado local. Nunca incluir la contraseña en el código, ZIP, historial o logs. Los valores de entorno administrados con Terraform pueden quedar en el estado aunque se marquen sensibles. Proteger el estado y sus copias. No usar ninguna credencial real.
5. Revisar personalmente un plan nuevo en el directorio propietario, con todos los endpoints locales. Cancelar si propone reemplazos, eliminaciones, recursos nuevos o cambios ajenos a la función. El desarrollador realiza el despliegue y verifica que se conserva el mapping. Para revertir, restaurar el manejador y paquete previos mediante el mismo estado propietario.

## Prueba integral manual

En una sesión SQL conectada exclusivamente al PostgreSQL aislado, verificar primero `SELECT current_database(), current_user;` y `SELECT version_num FROM alembic_version;`. Se espera `osakard_test` y la revisión `f832ad1c2470`. Si no se cumplen, detenerse. Verificar que el slug ficticio esté libre o corresponda al mismo ensayo. El desarrollador puede preparar el banco de prueba con esta operación local.

```sql
INSERT INTO banks (name, slug, is_active)
VALUES ('Fixture Bank', 'fixture-bank', true)
ON CONFLICT (slug) DO NOTHING;
```

Desde la raíz, en una sesión PowerShell desechable con AWS CLI configurada exclusivamente para el emulador, usar siempre el endpoint explícito. Los valores siguientes son ficticios. Verificar antes que no haya perfiles reales activos.

```powershell
$env:AWS_ACCESS_KEY_ID = 'test'
$env:AWS_SECRET_ACCESS_KEY = 'test'
$env:AWS_EC2_METADATA_DISABLED = 'true'
$endpoint = 'http://127.0.0.1:4566'
$key = 'incoming/fixtures/' + [guid]::NewGuid().ToString() + '.json'
aws --endpoint-url $endpoint --region us-east-1 s3api put-object --bucket osakard-raw-local --key $key --body pipelines/cloud/fixture.json
aws --endpoint-url $endpoint --region us-east-1 logs tail /aws/lambda/osakard-etl-test --since 10m
```

No consumir la cola manualmente mientras el mapping esté activo. Confirmar el procesamiento con consultas de lectura en la misma base de ensayo.

```sql
SELECT run_id, status, records_inserted, records_rejected, execution_notes
FROM etl_runs WHERE pipeline_name LIKE 'local_s3:%' ORDER BY run_id DESC LIMIT 10;

SELECT c.slug, c.is_active, v.validation_status, v.etl_run_id, s.source_url
FROM credit_cards c JOIN banks b USING (bank_id)
JOIN card_versions v USING (card_id)
JOIN data_sources s ON s.source_id = v.source_id
WHERE b.slug = 'fixture-bank';
```

En una base inicialmente vacía se espera una versión pendiente y una tarjeta inactiva. Reenviar el mismo archivo sin cambios con la misma clave y ETag debe devolver la ejecución previa. Repetir con otra clave debe generar otra ejecución sin duplicar la versión. Si faltan permisos o la conectividad falla, revisar los eventos y registros locales antes de reintentar. El desarrollador confirmó este comportamiento con el ejecutor Docker estricto. [Resultados del ensayo](13-ministack-runtime.md#resultado-del-ensayo-local)
