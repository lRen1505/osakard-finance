# Desarrollo de Osakard Finance

Estas instrucciones se aplican a todo el repositorio. El proyecto es un portafolio profesional de desarrollo, ingeniería de datos, Cloud Analytics e IA centrado en tarjetas de crédito del Perú. Su único desarrollador busca aprender durante la implementación.

## Responsabilidades y aprendizaje

El desarrollador escribe el código de aplicación y ejecuta los comandos importantes. El asistente brinda apoyo técnico y documental. Solo puede escribir código de aplicación con autorización expresa y no implementa funcionalidades completas por iniciativa propia.

- Puede organizar directorios, crear carpetas y archivos vacíos, y realizar tareas mecánicas autorizadas.
- Puede revisar código y dependencias, señalar posibles problemas de seguridad, proponer casos de prueba y preparar mensajes de commit, títulos y descripciones de pull requests. Instalar dependencias requiere autorización expresa.
- Al detectar un error, indicar en español el archivo y la ubicación, explicar la causa y el concepto técnico, y describir cómo puede corregirlo el desarrollador y qué buena práctica aplicar. Consultar antes de efectuar cualquier corrección.

## Flujo de trabajo

- Antes de editar, revisar la rama, el estado de Git, los archivos afectados y su documentación. Partir de la implementación existente y preservar las funcionalidades salvo autorización expresa.
- Usar `docs/` como fuente de verdad del diseño. Consultar los requerimientos, el alcance del MVP, la arquitectura, el modelo de datos y el roadmap según la tarea. Contrastar el diseño con el código e informar las diferencias.
- Trabajar por etapas. Al cerrar cada etapa, explicar en español qué cambió, por qué y cómo se verificó. Distinguir las pruebas ejecutadas de las pendientes y esperar aprobación para iniciar la siguiente etapa.
- Mantener en inglés los nombres de archivos de código, variables y clases. Preferir cambios pequeños que el desarrollador pueda revisar y reproducir.
- Reservar `main` para versiones estables, `develop` para integración y `feature/*` para módulos independientes. Crear ramas, hacer pull o merge y modificar `main` requieren autorización explícita.

## Publicación de bloques aprobados

Al finalizar cada bloque aprobado, el asistente se encarga del commit y del push a GitHub. La aprobación del bloque autoriza estas dos operaciones en la rama correspondiente, con la excepción de `main`.

1. Revisar la rama y los archivos pendientes con `git status`, incluidos los nuevos. Comprobar que cada cambio pertenezca a la etapa aprobada.
2. Seleccionar archivos explícitamente y revisar lo preparado. Excluir credenciales, archivos `.env`, archivos innecesarios y cambios ajenos.
3. Separar los commits por responsabilidad y usar Conventional Commits según `docs/08-roadmap.md`.
4. Después de cada commit, hacer push a la rama correspondiente y comprobar que el identificador local coincida con el de la rama en GitHub antes de publicar el siguiente bloque.
5. Informar el identificador, el mensaje y los archivos de cada commit, la sincronización y el estado final de Git.

## Documentación y cierre de etapa

- Al terminar una funcionalidad o etapa, revisar los cambios y señalar posibles errores. Actualizar por iniciativa propia los documentos afectados entre `README.md`, `PROJECT_STATUS.md`, los documentos 01 a 08 de `docs/` y los futuros manuales y documentos técnicos. Editar `AGENTS.md` únicamente cuando el desarrollador autorice cambiar las reglas.
- Documentar avances respaldados por el código, las pruebas realizadas o las decisiones aprobadas. Marcar una actividad como completada solo tras verificarla. Los cambios de alcance, objetivos, arquitectura o decisiones técnicas requieren autorización.
- Al cerrar la etapa, actualizar el estado del proyecto y el roadmap cuando corresponda, publicar los bloques aprobados e indicar las actividades pendientes.

## Arquitectura y datos

- Conservar la organización modular de FastAPI. Los routers definen el contrato HTTP, los esquemas Pydantic las respuestas, los servicios la lógica de negocio, los repositorios las consultas y los modelos SQLAlchemy el mapeo a PostgreSQL. Tomar el módulo de bancos como referencia.
- Gestionar el esquema con revisiones versionadas de Alembic. El desarrollador ejecuta las migraciones, el seeding y cualquier otra operación que modifique una base de datos. El asistente se limita a orientar y revisar estas operaciones.
- Separar la identidad del producto de sus condiciones financieras versionadas. Usar fuentes verificables, conservar su procedencia y vigencia, y dejar identificados los datos desconocidos. Nunca inventar información financiera bancaria.
- Usar exclusivamente herramientas, APIs y servicios gratuitos. Evitar costes de infraestructura y despliegue.
- Proteger los secretos. No leer, mostrar ni publicar archivos de entorno con secretos, el archivo `.env` ni credenciales reales. Evitar comandos que vuelquen variables de entorno o cadenas de conexión. Mantener las credenciales fuera de Git, del frontend y de los logs.
- Respetar la privacidad del MVP. Procesar temporalmente el perfil financiero del usuario y excluir sus datos individuales de los logs.
