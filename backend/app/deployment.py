"""Fail closed before importing the database module in the hosted entrypoint."""
import re

from fastapi.middleware.cors import CORSMiddleware


def settings(env):
    origin = env.get("FRONTEND_ORIGIN", "")
    if not re.fullmatch(r"https://[a-z0-9-]+(?:\.[a-z0-9-]+)+", origin):
        raise ValueError("A single HTTPS frontend origin is required")
    mode = env.get("OSAKARD_MODE")
    if mode == "demo":
        if any(env.get(key) for key in ("DB_HOST", "DB_USER", "DB_PASSWORD")):
            raise ValueError("Demo must have no database credentials")
    elif mode == "catalog":
        ref = env.get("SUPABASE_PROJECT_REF", "")
        host = env.get("DB_HOST", "")
        user = env.get("DB_USER", "")
        direct = host == f"db.{ref}.supabase.co" and user == "osakard_api"
        pooled = re.fullmatch(r"[a-z0-9-]+\.pooler\.supabase\.com", host) and user == f"osakard_api.{ref}"
        if not (re.fullmatch(r"[a-z0-9]{20}", ref) and (direct or pooled)
                and env.get("DB_PORT", "5432") == "5432" and env.get("DB_PASSWORD")
                and env.get("DB_SSLMODE") == "verify-full" and env.get("PGSSLROOTCERT")):
            raise ValueError("Verified TLS, project reference and API session login required")
    else:
        raise ValueError("Select demo or catalog explicitly")
    return mode, origin


def configure_origin(app, origin):
    app.add_middleware(CORSMiddleware, allow_origins=[origin], allow_methods=["GET", "POST"],
                       allow_headers=["Content-Type"], expose_headers=["X-Osakard-Mode"],
                       allow_credentials=False)
