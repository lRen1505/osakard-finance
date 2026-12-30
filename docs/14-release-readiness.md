# Decisión de lanzamiento de v0.1.0

## Demo y comparador

La demo local permite evaluar catálogo, filtros, detalle, fuentes, comparación, simulación, recomendaciones y abstención sin registro. Usa siete productos ficticios y SQLite temporal. Iniciar ambos procesos según la [guía de Windows](../frontend/README.md) y comprobar la franja de demostración antes de cada sesión. El catálogo real conserva 25 observaciones pendientes y cero fichas aprobadas en esta etapa. Tres fichas aprobadas permitirían un piloto acotado; el objetivo del MVP sigue siendo cinco entidades y 25 tarjetas.

## Evidencia técnica reproducible

- `python -m scripts.verify_database_roles --hosted-baseline` crea PostgreSQL 17 desechable. Reproduce las ACL predeterminadas sobre tablas, secuencias y funciones para los dos creadores observados, instala la revisión histórica, inserta un banco y una tarjeta ficticios y aplica las cuatro revisiones en orden. Comprueba revisión y conservación del vínculo. Luego prepara versiones vigentes, vencidas y pendientes y verifica las identidades de conexión del motor SQLAlchemy de FastAPI y del ETL. El catálogo HTTP solo muestra la publicación vigente; el ETL carga, registra incidencias y reconoce reentregas.
- La variante de permisos se selecciona con `SET osakard.preserve_public_temp='on'` en la **misma sesión administrativa** antes de ejecutar el SQL de roles. El verificador confirma el ACL de PUBLIC y la creación de tablas temporales por los dos logins. Las escrituras sobre el esquema público, publicación y modificación del indicador de exoneración siguen restringidas. La configuración predeterminada de base dedicada conserva el ensayo anterior en PostgreSQL 16.
- El rol ficticio `service_role` tiene BYPASSRLS y los privilegios predeterminados reproducidos. Se verificaron lectura de versiones pendientes y privilegio efectivo de actualización del indicador. Es una identidad privilegiada que debe quedar fuera de frontend, API y ETL. Decidir su acceso por separado antes de cualquier operación remota. El laboratorio no reproduce Auth, Storage, el pooler, extensiones, membresías completas, tráfico ni procesos internos del proveedor.
- El ensayo local con age 1.4.0 y PostgreSQL 17.12 recuperó 1 fila de revisión, 2 bancos y 3 tarjetas ficticias. Coincidieron secuencias, propietarios, ACL, restricciones, índices y RLS. La prueba automática usó una identidad efímera; la prueba manual de contraseña fue reportada por el desarrollador. El ensayo no acredita recuperación de producción. Antes de una copia real, verificar un anfitrión con almacenamiento y paginación protegidos: los discos C: y D: del equipo de prueba están descifrados y existe swap de WSL. Requerir autorización y una restauración verificada antes de migrar.
- `python -m scripts.measure_demo` levanta la API ficticia en loopback y sincroniza 20 clientes en cada recorrido. En Windows, 20/20 consultas de catálogo y 20/20 recomendaciones tuvieron respuesta útil. P95 por rango más próximo: 0,453 s y 0,358 s; máximos de 0,456 s y 0,359 s. Es una ráfaga con siete tarjetas. Repetir RNF01–03 en el destino previsto, incluyendo arranque en frío, detalle y simulación, antes de declarar rendimiento público.
- Las peticiones de perfil usan POST. Las respuestas de simulación y recomendaciones, incluidos los errores esperados, llevan `Cache-Control: no-store`. Un 422 devuelve un mensaje genérico y omite valores y claves del formulario rechazado. En producción también habrá que comprobar logs del proxy, trazas y caché de la plataforma.

## Sesión con diez participantes

Reservar 15 minutos por persona. Alternar móvil y escritorio y ofrecer navegación por teclado. Usar un identificador P01–P10, explicar que todos los productos son ficticios y usar el mismo perfil inventado. Registrar solo tiempos, éxito, necesidad de ayuda y observaciones anónimas. Evitar grabaciones, datos bancarios e ingresos personales.

| Tarea sin ayuda inicial | Qué observar |
|---|---|
| Encontrar una tarjeta con membresía base cero y comparar tres | Identifica la demo, distingue cero de «Sin verificar», encuentra fuentes y retira una alternativa. |
| Simular S/ 500 mensuales con las tarjetas 1 y 6 | Distingue base gratuita, base de S/ 75 y cargo aplicable desconocido. |
| Responder el cuestionario con ingresos de S/ 1.000 a S/ 2.000 y pago total | Cronometrar desde apertura hasta obtener resultados. Pedir que explique con sus palabras el motivo de una alternativa. |
| Cambiar a financiamiento y volver al perfil después de salir | Comprende la abstención, encuentra el formulario limpio y reconoce que la aprobación depende del banco. |

Al finalizar, preguntar por facilidad y claridad, cada una de 1 a 5. Contar 4–5 como positiva. Presentar por separado los dos resultados sobre diez y los tiempos individuales del cuestionario frente a la meta de menos de tres minutos. Objetivo de al menos 8/10 positivos en cada pregunta. Registrar barreras de acceso y errores financieros aunque el promedio sea favorable. **Sesiones realizadas en esta etapa: 0/10.**

## Primer catálogo real propuesto

Las tres CMR son candidatas para revisión conjunta porque una familia documental identifica variantes, moneda, membresía y umbrales. Los valores siguientes son referencias para revisores. Ninguna fila cambia el estado de publicación.

| Variante | Evidencia de base y vía por gasto | Condición específica de aceptación |
|---|---|---|
| CMR Visa | S/ 69 anuales; S/ 100 en cada uno de los 12 meses previos | Vincular la ficha Visa con la denominación Clásica de la hoja aplicable y confirmar segmento, vigencia y conceptos elegibles. |
| CMR Visa Platinum | S/ 190; S/ 250 en cada mes | Acreditar el localizador Platinum, requisitos propios y condiciones de recompensas; evitar heredar las de Visa. |
| CMR Visa Signature | S/ 290; S/ 1.000 en cada mes | Acreditar la fila Signature y su elegibilidad; comprobar que un mes bajo el umbral interrumpe la vía de gasto aunque se alcance el total anual. |

Para las tres, resolver tres frente a seis abonos de sueldo y su cohorte, separar cobro de devolución, y verificar puntos de compras del año calendario anterior, porcentajes y exclusiones. Vincular el seguro a fecha y cohorte: el 01/01/2027 cambia la prima y el tope. Completar trazabilidad de tasas, comisiones, requisitos y revisiones de cobertura. Con aprobación explícita de las fichas, habilitar primero búsqueda, detalle y comparación de cargos base en PEN con fuente, fecha y advertencias. Mantener indeterminado el neto cuando falte evidencia y excluir esa estimación del ranking. Una membresía corroborada no basta para aprobar una ficha. [Tarifario CMR, nota 5](https://assets.ctfassets.net/jsyhqx93uo07/2yRfBioC7txXePTyIFL4xK/aff5a8816b96ee6cdcea9069afbe7f98/01_Tarifario_CMR_V01__1___1___1_.pdf) · [Contratos por vigencia](https://www.bancofalabella.pe/contratos) · [Promoción por sueldo](https://www.bancofalabella.pe/promociones/detalle/membresia-cmr).

## Despliegue gratuito propuesto, pendiente de aprobación

1. Mantener Vercel como destino del roadmap. Confirmar que el portafolio personal cumple Hobby y que las cuotas vigentes cubren el piloto con presupuesto S/ 0. Usar el subdominio incluido y mantener desactivado cualquier servicio de pago. [Plan Hobby](https://vercel.com/docs/plans/hobby)
2. Para el piloto inmediato usar la demo local. Si se aprueba una demo pública, preparar un entrypoint ASGI dedicado a datos ficticios y probar su inicialización en frío y la identificación visible de demo. Para el comparador real usar el backend con el login de consulta solo después de verificar roles y recuperar un respaldo en un destino aislado. Mantener el ETL fuera del servicio web.
3. Para una futura vista previa, construir Vite con `npm ci` y `npm run build` (añadir `-- --mode demo` únicamente para la demo); servir `frontend/dist`. Enrutar `/api/v1/*` al backend FastAPI preservando método, ruta y estado HTTP. Validar el entrypoint, el empaquetado desde la raíz, los requisitos de Python y el límite de conexiones por instancia. Inyectar la configuración de la API solo en el servidor. [FastAPI en Vercel](https://vercel.com/docs/frameworks/backend/fastapi)
4. Antes de promoción, comprobar redirección HTTP a HTTPS, certificado válido para el host, expiración y ausencia de contenido mixto. Probar health, catálogo vacío, 404, 422, perfil y abstención desde el mismo origen. Revisar cabeceras de caché y que ningún registro incluya el cuerpo o datos financieros. Repetir desde móvil y simular fallo de la API. Ante fallo, retirar la vista previa o volver a la versión frontend/backend anterior compatible; mantener las operaciones de base de datos bajo autorización separada.
5. Someter a decisión los resultados, cuota, mediciones en destino y evaluación de participantes antes de etiquetar v0.1.0 o promover producción. En esta etapa no se ha comprobado HTTPS público ni se ha desplegado una vista previa.
