"""Decode only messages emitted by the local S3 -> SQS notification."""

import json
import re
from dataclasses import dataclass
from hashlib import sha256
from urllib.parse import unquote_plus

BUCKET = "osakard-raw-local"
QUEUE = "arn:aws:sqs:us-east-1:000000000000:osakard-etl-local"
MAX_SIZE = 1024 * 1024


@dataclass(frozen=True)
class ObjectRef:
    key: str
    etag: str
    size: int | None

    @property
    def identity(self) -> str:
        return sha256(f"{BUCKET}\n{self.key}\n{self.etag}".encode()).hexdigest()


def records(envelope: dict) -> list[dict]:
    items = envelope["Records"]
    if not isinstance(items, list) or not items:
        raise ValueError("Missing records")
    return items


def decode(event: dict) -> list[ObjectRef]:
    objects = []
    for message in records(event):
        if message["eventSource"] != "aws:sqs" or message["eventSourceARN"] != QUEUE:
            raise ValueError("Unexpected queue")
        body = json.loads(message["body"])
        if body.get("Event") == "s3:TestEvent":
            if body.get("Bucket", BUCKET) != BUCKET:
                raise ValueError("Unexpected test bucket")
            continue
        for record in records(body):
            if record["eventSource"] != "aws:s3" or not record["eventName"].startswith("ObjectCreated:"):
                raise ValueError("Unexpected notification")
            if record["s3"]["bucket"]["name"] != BUCKET:
                raise ValueError("Unexpected bucket")
            obj = record["s3"]["object"]
            key = unquote_plus(obj["key"], errors="strict")
            if not re.fullmatch(r"incoming/fixtures/[A-Za-z0-9][A-Za-z0-9 _.-]{0,119}\.json", key):
                raise ValueError("Expected a local fixture key")
            etag = obj["eTag"]
            if not re.fullmatch(r"[a-fA-F0-9]{32}(-[1-9][0-9]{0,4})?", etag):
                raise ValueError("Invalid ETag")
            size = obj.get("size")
            if size is not None and (type(size) is not int or not 0 < size <= MAX_SIZE):
                raise ValueError("Invalid object size")
            objects.append(ObjectRef(key, etag, size))
    return objects
