"""ASGI entrypoint for the backend Vercel project (repository root)."""
import atexit
import os
from contextlib import ExitStack

from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from backend.app.deployment import configure_origin, settings

mode, origin = settings(os.environ)
if mode == "demo":
    from frontend.demo_api import demo_application

    resources = ExitStack()
    app = resources.enter_context(demo_application())
    atexit.register(resources.close)
else:
    if os.environ.get("VERCEL") != "1":
        raise RuntimeError("Hosted catalog requires the deployment environment")
    from backend.app.main import app

from backend.app.db.database import engine


@app.get("/api/v1/ready", include_in_schema=False)
def ready():
    try:
        with engine.connect() as connection:
            if mode == "catalog" and connection.scalar(text("SELECT current_user")) != "osakard_api":
                return JSONResponse({"status": "unavailable"}, status_code=503)
            connection.execute(text("SELECT no_waiver_verified FROM public.card_fees LIMIT 0")
                               if mode == "catalog" else text("SELECT no_waiver_verified FROM card_fees LIMIT 0"))
    except SQLAlchemyError:
        return JSONResponse({"status": "unavailable"}, status_code=503)
    return {"status": "ready"}


@app.middleware("http")
async def identify_dataset(request, call_next):
    response = await call_next(request)
    response.headers["X-Osakard-Mode"] = mode
    return response


configure_origin(app, origin)
