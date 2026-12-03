# Desarrollo de Osakard Finance

Estas instrucciones se aplican a todo el repositorio. El proyecto es un portafolio profesional de desarrollo, ingeniería de datos, Cloud Analytics e IA centrado en tarjetas de crédito del Perú. Su único desarrollador busca aprender durante la implementación.

## Flujo de trabajo

- Antes de editar, revisar la rama, el estado de Git, los archivos afectados y su documentación. Partir de la implementación existente y preservar las funcionalidades salvo autorización expresa.
- Usar `docs/` como fuente de verdad del diseño. Consultar los requerimientos, el alcance del MVP, la arquitectura, el modelo de datos y el roadmap según la tarea. Contrastar el diseño con el código e informar las diferencias.
- Trabajar por etapas. Al cerrar cada etapa, explicar en español qué cambió, por qué y cómo se verificó. Distinguir las pruebas ejecutadas de las pendientes y esperar aprobación para iniciar la siguiente etapa.
- Mantener en inglés los nombres de archivos de código, variables y clases. Preferir cambios pequeños que el desarrollador pueda revisar y reproducir.
- Reservar `main` para versiones estables, `develop` para integración y `feature/*` para módulos independientes. Crear ramas, hacer commit, push o merge requiere autorización explícita. Seguir las convenciones de Git de `docs/08-roadmap.md`.

## Arquitectura y datos

- Conservar la organización modular de FastAPI. Los routers definen el contrato HTTP, los esquemas Pydantic las respuestas, los servicios la lógica de negocio, los repositorios las consultas y los modelos SQLAlchemy el mapeo a PostgreSQL. Tomar el módulo de bancos como referencia.
- Gestionar el esquema con revisiones versionadas de Alembic. Ejecutar migraciones o modificar Supabase, incluido el seeding, requiere autorización explícita.
- Separar la identidad del producto de sus condiciones financieras versionadas. Usar fuentes verificables, conservar su procedencia y vigencia, y dejar identificados los datos desconocidos. Nunca inventar información financiera bancaria.
- Usar exclusivamente herramientas, APIs y servicios gratuitos. Evitar costes de infraestructura y despliegue.
- Proteger los secretos. No leer, mostrar ni publicar archivos de entorno con secretos, el archivo `.env` ni credenciales reales. Evitar comandos que vuelquen variables de entorno o cadenas de conexión. Mantener las credenciales fuera de Git, del frontend y de los logs.
- Respetar la privacidad del MVP. Procesar temporalmente el perfil financiero del usuario y excluir sus datos individuales de los logs.
