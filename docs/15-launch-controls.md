# Controles para decidir el lanzamiento

## Privilegios de servicio

La API usa osakard_api para consultar publicaciones. El ETL usa osakard_etl para cargar observaciones pendientes. Ninguno necesita service_role. La clave de servicio de Supabase puede participar en operaciones administrativas de aplicaciones externas; el ensayo no identifica consumidores reales. BYPASSRLS conserva su significado para los objetos a los que el rol tenga acceso. [Roles de Supabase](https://supabase.com/docs/guides/database/postgres/roles)

En PostgreSQL 17 desechable, ejecutar desde la raíz `python -m scripts.verify_database_roles --hosted-baseline`. El ensayo reproduce acceso excesivo, aplica dos veces `infrastructure/postgresql/restrict_service_role.sql`, comprueba denegaciones efectivas y conserva objetos testigo ajenos en public y en otro esquema. Verifica la API y el ETL con sus propios logins. El script delimita tablas del proyecto y secuencias propias. Conserva atributos de rol, permisos de base y esquema, TEMPORARY de PUBLIC y objetos gestionados. Las ACL predeterminadas siguen vigentes: revisar cada alta de objeto antes de otorgar acceso. Una ruta de permisos heredados que sobreviva debe abortar la transacción.

Antes de solicitar aplicación remota: identificar integraciones que usen la clave de servicio, propietarios, membresías, permisos efectivos por columna, concesiones con opción de delegación, vistas y funciones SECURITY DEFINER que expongan esas relaciones. Registrar ACL previas y probar su restauración exacta en una copia. Ejecutar primero respaldo y restauración autorizados; ensayar migraciones, roles y restricción en ese orden. Validar Auth, Storage y clientes en el entorno de destino con autorización separada. Si hay una dependencia externa, identificar la operación concreta antes de decidir una excepción. Revertir mediante las concesiones previamente registradas para cada objeto; una reversión de la revisión 78a24bc35ef1 requiere preservar las confirmaciones manuales que la columna perdería.

## Respaldo y paginación

Los discos de Windows examinados están descifrados y WSL tiene intercambio. Para trabajar sin alterar Windows, usar un equipo ya disponible con disco, swap y temporales cifrados, o arrancar Linux desde un medio disponible con discos internos desmontados, swap desactivado, volcados e hibernación deshabilitados. Comprobar `lsblk -f`, `findmnt`, `swapon --show`, permisos del destino y rutas efectivas de datos, logs y temporales de PostgreSQL y Docker. Incluir el almacenamiento de restauración. Ante paginación o persistencia sin protección, detenerse. Estos caminos no tienen coste adicional si se dispone del equipo o medio; ambos requieren ensayo en el anfitrión elegido.

Transferir pg_dump 17 a age por flujo binario y el descifrado a pg_restore; controlar los códigos de salida individuales y descartar resultados parciales. Conservar solo archivo cifrado en destino restringido, SHA-256, versión e inventario. Custodiar la recuperación por separado. Antes de los datos reales repetir con ficticios y comparar recuentos, secuencias, restricciones, ACL y RLS. El ensayo previo y las limitaciones del anfitrión figuran en la [guía de validación](14-release-readiness.md).

## Primer catálogo propuesto

Inventario histórico: 25 pendientes. Reutilizamos la revisión anterior; la vigencia en la fecha de publicación requiere nueva comprobación documental. Los importes siguientes son referencias de revisión de membresía base anual, no cotizaciones ni cargos netos.

| Banco y variantes | Evidencia y decisión pendiente |
|---|---|
| Falabella, CMR Visa (PEN 69), Platinum (190), Signature (290) | Prioridad por existir tarifario y localizador por variante. Contrastar PEN 100, 250 y 1000 respectivamente en **cada** mes de doce. Verificar identidad Clásica/Visa, elegibilidad de puntos del año anterior y exoneración parcial/total, tres o seis abonos consecutivos y devolución posterior por sueldo. Confirmar cohorte, prima y tope del seguro al 01/01/2027. Revisar cada ficha por separado. [Fuentes y criterios por variante](14-release-readiness.md) |
| BCP, Visa Platinum, Signature e Infinite Qore; AMEX Clásica, Oro, Platinum y Black | Separar promedio de mínimo por ciclo, uso mensual y límites estrictos o inclusivos. Conciliar metas y vínculo bancario en Infinite; descartar tarifario Visa para AMEX Platinum. [Índice oficial](https://www.viabcp.com/tasasytarifas) |
| Interbank, AMEX Benefit, Green, Gold, Platinum, Black y The Platinum Card | Una compra mensual sin mínimo monetario documentado no equivale a PEN 1. Resolver edición y variantes de BIP-4221 y separar membresía de ejemplos de TCEA. [Productos Benefit](https://interbank.pe/es/tarjetas/tarjetas-credito/millas-benefit) |
| BBVA, Visa Bfree, Visa Signature, Mastercard Black y Visa Infinite | Contrastar promedio de doce ciclos, uso en cada mes y excepciones PRIME para Black e Infinite. Un umbral desconocido no confirma cobro íntegro. [Exoneración](https://www.bbva.pe/personas/productos/tarjetas/beneficios/exoneracion-de-membresia.html) |
| Scotiabank, Visa Smart, Mastercard Clásica, Visa Oro, Platinum e Infinite | Separar base en USD y meta anual en PEN, consumo por ciclo y condición de mora. Mantener indeterminado el neto en PEN sin conversión sustentada. [Membresía](https://www.scotiabank.com.pe/blog/tarjetas/tarjetas-de-credito/membresia-tarjeta-credito) |

Para una primera publicación, revisar por versión fuente, localizador, moneda, importe, cohorte, vigencia y excepciones. Autorizar por separado activación del producto y publicación de la versión: el listado histórico de tarjetas activas y el catálogo versionado tienen criterios distintos. Habilitar primero detalle y comparación de bases verificadas; mantener desconocidos exoneración aplicable, seguro, recompensas y beneficio neto donde falte evidencia. Exigir suficiencia para simulación y ranking. Una ficha rechazada o pendiente sigue fuera de publicación.

## Preparación de alojamiento gratuito

Dos proyectos Vercel Hobby para uso personal no comercial, sujetos a cuotas. Verificar elegibilidad y límites antes de autorizar cualquier despliegue. Backend desde raíz con Python 3.12, ASGI index:app, dependencias en requirements.txt. Frontend desde frontend/ con npm ci, build:hosted y dist. Ambos desactivan despliegue automático por Git. [Hobby](https://vercel.com/docs/plans/hobby) · [FastAPI](https://vercel.com/docs/frameworks/backend/fastapi)

| Ámbito | Configuración |
|---|---|
| Ambos | OSAKARD_MODE explícito: demo o catalog. Separar proyectos/entornos y verificar la franja de datos ficticios. |
| Frontend | VITE_API_ORIGIN es el origen HTTPS público de la API; toda variable VITE_ es visible. |
| API | FRONTEND_ORIGIN es el origen HTTPS exacto autorizado por CORS. Demo usa SQLite temporal por instancia y siete ejemplos. |
| Solo catálogo real | SUPABASE_PROJECT_REF, DB_HOST, DB_PORT=5432, DB_NAME, DB_USER del rol de consulta, DB_PASSWORD en el gestor de secretos, DB_SSLMODE=verify-full y PGSSLROOTCERT apuntando a una CA de confianza accesible en el runtime. Ensayar resolución, cadena TLS, concurrencia, cold start y máximo de conexiones con el proveedor antes de promover. |

Con autorización de vista previa, verificar certificado y redirección HTTP→HTTPS, rutas /api/v1/health y /api/v1/ready, preflight permitido y origen ajeno denegado, 404, 422, identificación del conjunto de datos, consola sin contenido mixto y ausencia de caché en respuestas de perfil. Readiness comprueba identidad y lectura de una columna del esquema en catálogo; repetir los recorridos completos. Revisar errores y registros de plataforma con perfil ficticio: registrar estado, ruta normalizada, latencia y correlación; excluir cuerpos, parámetros, identificadores financieros y secretos. Si hay exposición o confusión de modos, retirar el acceso y volver a la pareja frontend/API conocida del mismo modo. Probar la reversión y observar cuotas antes de promocionar. Pendientes: HTTPS y logs reales, piloto de diez personas, decisión de etiqueta y lanzamiento.
