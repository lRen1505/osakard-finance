# MiniStack 1.6.2 en Docker Desktop para Windows

## Diagnóstico

El desarrollador confirmó la llegada de eventos y el fallo de importación de ArgsKwargs antes del handler. El proceso local usa Alpine con musl y CPython 3.13.18. El ZIP requiere CPython 3.11 x86_64 y glibc, compatible con [Lambda Python 3.11 sobre Amazon Linux 2](https://docs.aws.amazon.com/lambda/latest/dg/python-image.html). Conservar el ZIP instalado. Su hash coincide con el local.

Verificamos en el código instalado de [MiniStack](https://ministack.org/docs/configuration) que LAMBDA_EXECUTOR=docker selecciona Docker y LAMBDA_STRICT=1 impide volver al ejecutor local si Docker falla. El contenedor original carece de socket. El nuevo usa una red propia y un alias de imagen local con prefijo de registro en loopback para evitar descargas desde ECR. La imagen fijada proviene de [Docker Hub](https://hub.docker.com/r/amazon/aws-lambda-python/tags). El ping al daemon y la resolución del alias pasaron en una instancia desechable. [El socket permite controlar el host](https://docs.docker.com/engine/security/). Usar solo en el laboratorio privado con código de confianza. Los destinos locales del adaptador y la CLI no constituyen un cortafuegos para código arbitrario.

La persistencia de objetos S3 es independiente de los metadatos. MiniStack guarda los servicios cargados durante lifespan.shutdown. Lambda guarda además el código en lambda-blobs. Observamos iam.json y s3.json, sin instantáneas de SQS ni Lambda. Los logs muestran guardado de IAM el 22/12/2026 a las 06:42:31 UTC y cargas a las 06:42:32 y el 23/12 a las 21:37:54 sin otro cierre registrado. El contenedor antiguo con sufijo -old tampoco tenía el montaje /data. Un cierre interrumpido, otro volumen o una instantánea incompleta podrían explicar pérdidas. No se demostró la causa ni que el rol estuviera en la instantánea. Comparar siempre con la misma cuenta, región y volumen.

## Resultado del ensayo local

El desarrollador completó el ensayo en MiniStack 1.6.2 con el ejecutor Docker estricto. El respaldo en frío y las instantáneas del volumen activo pasaron la comprobación `Snapshots OK`.

| Evento | Ejecución ETL | Resultado en PostgreSQL |
|---|---|---|
| Primera carga | 43 · `success` | 1 inserción y 0 rechazos. `fixture-sample` quedó inactiva con una única versión `pending` vinculada a la ejecución 43. |
| Mismo contenido con una clave nueva | 44 · `success` | 0 inserciones y 0 rechazos. Se conservó la versión vinculada a la ejecución 43. |
| Misma clave y mismo ETag | Lambda se invocó otra vez | El número de ejecuciones y de versiones permaneció igual. |

Tras detener y arrancar MiniStack de forma ordenada, el servicio volvió a `healthy`. `Test-LabInventory` confirmó el inventario y el ZIP. SQS mostró 0 mensajes visibles y 0 en vuelo. S3 conservó el ETag. PostgreSQL permaneció activo durante el reinicio de MiniStack y conservó los resultados.

El ensayo cubre el laboratorio local y un apagado ordenado. AWS real y la recuperación tras un apagado abrupto quedan fuera de su alcance. La causa de la pérdida anterior de recursos sigue indeterminada.

## 1. Preverificación sin despliegue

Usar una sesión PowerShell nueva y dedicada. Ejecutar cada bloque por separado. Ante cualquier error detenerse. El script usa credenciales ficticias en ese proceso. No ejecutar Terraform ni cambiar su estado. No usar down, prune o dos escritores sobre /data.

```powershell
Set-Location D:\Proyecto_OsakaFinance\osakard-finance
. .\infrastructure\ministack\lab.ps1
Invoke-LabDocker context show
Invoke-LabDocker volume inspect osakard-ministack-data --format '{{.Name}}'
Invoke-LabDocker inspect osakard-ministack --format '{{range .Mounts}}{{.Name}} {{.Destination}}{{end}}'
Test-LabInventory
Get-LabResults
Test-LabRuntime
```

Confirmar Docker Desktop local y osakard-ministack-data en /data. Si falta la imagen Lambda, ejecutar `Invoke-LabDocker pull --platform linux/amd64 $runtime` y repetir la sonda. Esta importa el ZIP sin red y después comprueba salud HTTP y negociación PostgreSQL desde Docker. El handler en modo docker requiere host.docker.internal privado, puertos 4566 y 55432. Si falla, detenerse sin exponer los servicios a la LAN.

**Revisar mensajes antes de continuar.** En la consulta inicial había dos mensajes en vuelo. Detener productores y confirmar que cualquier reentrega sea exclusivamente de ensayos ficticios autorizados. Si hay dudas, detenerse. No purgar la cola. El banco fixture-bank ya estaba activo en osakard_test. Las reentregas pueden escribir al arrancar.

## 2. Preparar la imagen y respaldar en frío

```powershell
$id = Invoke-LabDocker image inspect $runtime --format '{{.Id}}'
$prior = Invoke-LabDocker image ls --no-trunc --quiet $runtimeAlias
if ($prior -and $prior -ne $id) { throw 'Alias ocupado' }
if (!$prior) { Invoke-LabDocker image tag $runtime $runtimeAlias }
if ((Invoke-LabDocker image inspect $runtimeAlias --format '{{.Id}}') -ne $id) { throw 'Imagen incorrecta' }
Invoke-LabDocker image inspect $mini --format '{{.Id}}'
```

Solo el desarrollador debe ejecutar el cambio. La parada permite guardar el estado en memoria. La copia privada contiene datos de laboratorio y queda fuera de Git.

```powershell
$since = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
Invoke-LabDocker stop --time 120 osakard-ministack
if ((Invoke-LabDocker inspect osakard-ministack --format '{{.State.Running}}') -ne 'false') { throw 'Servicio activo' }
$backup = 'osakard-checkpoint-' + [guid]::NewGuid().ToString()
Invoke-LabDocker volume create $backup
$src = 'type=volume,source=osakard-ministack-data,target=/src,readonly'
Invoke-LabDocker run --rm --pull never --network none --entrypoint cp --mount $src --mount "type=volume,source=$backup,target=/dst" $mini -a /src/. /dst/
$check = "from pathlib import Path; import sys; p=Path('/src/ministack-state'); assert all((p/f).stat().st_size and (p/f).stat().st_mtime >= int(sys.argv[1]) for f in ['s3.json','iam.json','sqs.json','lambda.json']); assert any(x.is_file() and x.stat().st_size for x in (p/'lambda-blobs').rglob('*')); print('Snapshots OK')"
Invoke-LabDocker run --rm --pull never --network none --entrypoint python --mount "type=volume,source=$backup,target=/src,readonly" $mini -B -c $check $since
```

Anotar el nombre del respaldo. Si faltan instantáneas recientes, conservar ambos volúmenes y diagnosticar el cierre antes de arrancar. La presencia de archivos no garantiza que se restauren las notificaciones y el mapping.

## 3. Iniciar el ejecutor estricto

```powershell
Invoke-LabDocker @compose up -d --no-recreate --no-build --pull never
Invoke-LabDocker @compose ps
Invoke-LabDocker exec osakard-ministack-runtime python -B -c "import docker,os; assert docker.from_env().ping() and os.environ['LAMBDA_EXECUTOR']=='docker' and os.environ['LAMBDA_STRICT']=='1'"
```

Cuando esté saludable, comprobar los recursos restaurados antes de enviar datos.

```powershell
Test-LabInventory
Get-LabResults
```

Si faltan recursos, detener la prueba y conservar el respaldo. Para volver al ejecutor anterior con el estado del volumen activo, ejecutar por separado `Invoke-LabDocker @compose stop -t 120` y, solo tras confirmar su parada, `Invoke-LabDocker start osakard-ministack`. Esto no recupera recursos ya perdidos ni revierte escrituras SQL.

## 4. Probar de extremo a extremo

```powershell
$key = 'incoming/fixtures/' + [guid]::NewGuid().ToString() + '.json'
Invoke-LabAws s3api put-object --bucket $bucket --key $key --body pipelines/cloud/fixture.json
Start-Sleep -Seconds 30
Test-LabInventory
Get-LabResults
Invoke-LabAws logs tail /aws/lambda/osakard-etl-test --since 10m | Select-String -AllMatches 'ImportModuleError|ArgsKwargs|Task timed out|Runtime.ExitError|REPORT RequestId' | ForEach-Object { $_.Matches.Value }
```

Esperar el procesamiento asíncrono. Comparar con la línea base. Exigir ejecución satisfactoria sin rechazos, tarjeta inactiva y versión pendiente vinculada al ETL. Si ya existía la versión, comprobar deduplicación. La ausencia de errores en logs por sí sola es insuficiente.

```powershell
Invoke-LabAws s3api put-object --bucket $bucket --key $key --body pipelines/cloud/fixture.json
Start-Sleep -Seconds 30
Get-LabResults
Test-LabInventory
```

Con la misma clave y ETag esperar reutilización de la ejecución sin duplicados. Confirmar nueva entrega en logs. Si la cola está vacía y el ensayo fue satisfactorio, verificar persistencia tras otra parada controlada.

```powershell
$since = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
Invoke-LabDocker @compose stop -t 120
Invoke-LabDocker run --rm --pull never --network none --entrypoint python --mount $src $mini -B -c $check $since
Invoke-LabDocker @compose start
```

Tras recuperar la salud, ejecutar `Test-LabInventory`, `Get-LabResults` e `Invoke-LabAws s3api head-object --bucket $bucket --key $key --query ETag`. Comparar con los valores previos. Cerrar la sesión dedicada. No publicar las 25 tarjetas pendientes.
