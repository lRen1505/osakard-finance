"""Local Lambda entry point. SQS acknowledges the invocation only on success."""

import json
from hashlib import sha256

from sqlalchemy import select, text
from sqlalchemy.orm import sessionmaker

from backend.app.models import EtlRun
from pipelines.catalog import Observation, extract
from pipelines.cloud.events import BUCKET, ObjectRef, decode
from pipelines.cloud.local import local_engine, read_object
from pipelines.load import load_batch

class FixtureObservation(Observation):
    sources = {"fixture-bank": "https://example.invalid/catalog"}


def consume(ref: ObjectRef, sessions, fetch) -> dict:
    identity = ref.identity
    pipeline = f"local_s3:{identity}"
    with sessions.begin() as db:
        if db.get_bind().dialect.name == "postgresql":
            # Serialize redeliveries across workers until the outer commit.
            lock = int.from_bytes(bytes.fromhex(identity[:16]), "big", signed=True)
            db.execute(text("SELECT pg_advisory_xact_lock(:key)"), {"key": lock})
        previous = db.scalar(select(EtlRun).where(EtlRun.pipeline_name == pipeline))
        if previous is not None:
            return {"run_id": previous.run_id, "status": previous.status, "replayed": True}

        payload = fetch(ref)
        batch = extract(payload, model=FixtureObservation)
        run = load_batch(db, batch)
        run.pipeline_name = pipeline
        run.execution_notes = json.dumps({
            "bucket": BUCKET, "key": ref.key, "etag": ref.etag,
            "sha256": sha256(payload).hexdigest(), "summary": run.execution_notes,
        }, sort_keys=True)
        return {"run_id": run.run_id, "status": run.status, "replayed": False}


def lambda_handler(event, context):
    try:
        refs = decode(event)
        if not refs:
            return {"processed": 0}
        engine = local_engine()
        try:
            sessions = sessionmaker(engine, autoflush=False)
            for ref in refs:
                result = consume(ref, sessions, read_object)
                print(json.dumps(result, sort_keys=True))
        finally:
            engine.dispose()
        return {"processed": len(refs)}
    except Exception:
        # Do not expose payloads, connection details, or signed requests to logs.
        raise RuntimeError("Local ETL delivery failed") from None
