# Frontend de Osakard Finance

React, Vite y Tailwind CSS consumen FastAPI a través de rutas relativas bajo `/api/v1`. El proxy de desarrollo y de previsualización apunta a `127.0.0.1:8000`. El catálogo muestra únicamente lo que devuelve el endpoint de publicaciones. El navegador envía el perfil por POST, mantiene los resultados en memoria y descarta el formulario al salir de la pantalla.

## Prueba personal en Windows

Requisitos: Node 22.12 o posterior compatible con Vite, npm, Microsoft Edge y el entorno Python del repositorio con las dependencias del backend. Desde la raíz, iniciar la API de demostración en una terminal PowerShell.

```powershell
.\.venv\Scripts\python.exe -m frontend.demo_api
```

Esta API usa los routers y servicios de FastAPI con siete tarjetas ficticias y SQLite temporal. Al cerrar el proceso de forma ordenada se libera la base de demostración. En otra terminal, desde la raíz:

```powershell
Set-Location frontend
npm.cmd ci
npm.cmd run dev -- --mode demo
```

Abrir [la aplicación local](http://127.0.0.1:5173). La franja de demostración identifica los datos ficticios. Para probar el catálogo vacío, detener solo la API de demostración con Ctrl+C y arrancarla de nuevo con `--empty`.

| Recorrido | Qué comprobar |
|---|---|
| Catálogo | Buscar por nombre, filtrar por banco, recompensa, membresía y costo fijo en su moneda. La segunda página muestra la séptima tarjeta. |
| Detalle y comparación | Seleccionar dos o tres tarjetas, quitar una y consultar condiciones, fechas, fuentes y advertencias. |
| Simulación anual | Desde la ficha 1, simular S/ 500 mensuales. Contrastar su membresía cero con la membresía sin verificar de la ficha 7. |
| Perfil | Ingresar S/ 1000 a 2000 y S/ 500 de gasto con pago total. Revisar los motivos de hasta tres alternativas. Cambiar a financiamiento y comprobar la abstención. |
| Accesibilidad y privacidad | Navegar con Tab, Mayús+Tab y Enter. Probar la vista estrecha. Salir del perfil y volver para comprobar que los campos están vacíos. |

## Verificaciones automatizadas

Cerrar los dos servidores con Ctrl+C para liberar los puertos 8000 y 5173. Desde `frontend/`:

```powershell
npm.cmd test
npm.cmd run build
```

Playwright abre sus propios servidores en loopback. Comprueba el recorrido en escritorio y en un viewport móvil con Edge en Windows. Fuera de Windows usa Chromium de Playwright. Los recorridos financieros consultan FastAPI y SQLite. El caso de carga, error y recuperación intercepta la respuesta del catálogo. El build se genera en `frontend/dist/`. El despliegue deberá enrutar `/api/v1` al backend bajo el mismo origen.
