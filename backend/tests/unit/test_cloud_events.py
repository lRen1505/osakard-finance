import json
from unittest.mock import Mock

import pytest

from pipelines.cloud import local, worker
from pipelines.cloud.events import BUCKET, MAX_SIZE, QUEUE, ObjectRef, decode

pytestmark = pytest.mark.unit
ETAG = "a" * 32
KEY = "incoming/fixtures/a+b.json"


def envelope(body):
    return {"Records": [{"eventSource": "aws:sqs", "eventSourceARN": QUEUE,
                         "body": json.dumps(body)}]}


def notification(key=KEY, etag=ETAG, size=2, bucket=BUCKET):
    return envelope({"Records": [{
        "eventSource": "aws:s3", "eventName": "ObjectCreated:Put",
        "s3": {"bucket": {"name": bucket}, "object": {"key": key, "eTag": etag, "size": size}},
    }]})


def test_decode_and_ignore_probe():
    event = notification()
    event["Records"].append(envelope({"Event": "s3:TestEvent"})["Records"][0])
    assert decode(event) == [ObjectRef("incoming/fixtures/a b.json", ETAG, 2)]
    assert worker.lambda_handler(envelope({"Event": "s3:TestEvent"}), None) == {"processed": 0}


@pytest.mark.parametrize("override", [
    {"bucket": "outside"}, {"key": "incoming/catalog.json"}, {"etag": "*"},
    {"key": "incoming/fixtures/..%2Ffile.json"}, {"key": "incoming/fixtures/a.json?b"},
    {"size": -1}, {"size": MAX_SIZE + 1}, {"size": True},
])
def test_reject_untrusted_events(override):
    with pytest.raises(ValueError):
        decode(notification(**override))


def test_other_queue():
    event = notification()
    event["Records"][0]["eventSourceARN"] = "other"
    with pytest.raises(ValueError):
        decode(event)


@pytest.mark.parametrize("address", ["8.8.8.8", "169.254.169.254", "0.0.0.0"])
def test_docker_must_resolve_privately(monkeypatch, address):
    monkeypatch.setenv("OSAKARD_LOCAL_MODE", "docker")
    monkeypatch.setattr(local, "gethostbyname", lambda _: address)
    with pytest.raises(RuntimeError):
        local.local_address()


def test_no_implicit_endpoint(monkeypatch):
    monkeypatch.delenv("OSAKARD_LOCAL_MODE", raising=False)
    with pytest.raises(KeyError):
        local.local_address()
    monkeypatch.setenv("PGHOSTADDR", "invalid")
    with pytest.raises(RuntimeError, match="libpq"):
        local.local_engine()


@pytest.mark.parametrize("status,etag,data", [
    (302, ETAG, b"[]"), (412, ETAG, b"[]"), (200, "other", b"[]"),
    (200, ETAG, b"["), (200, ETAG, b"[]"),
])
def test_conditional_get(monkeypatch, status, etag, data):
    monkeypatch.setenv("OSAKARD_LOCAL_MODE", "host")
    signer = Mock(return_value={"If-Match": f'"{ETAG}"'})
    monkeypatch.setattr(local, "signed_headers", signer)
    transport = Mock()
    monkeypatch.setattr(local, "HTTPConnection", transport)
    response = transport.return_value.getresponse.return_value
    response.status = status
    response.getheader.return_value = f'"{etag}"'
    response.read.return_value = data
    ref = decode(notification())[0]
    if (status, etag, data) == (200, ETAG, b"[]"):
        assert local.read_object(ref) == data
    else:
        with pytest.raises((RuntimeError, ValueError)):
            local.read_object(ref)
    transport.assert_called_once_with("127.0.0.1", 4566, timeout=4)
    signer.assert_called_once_with("127.0.0.1", f"/{BUCKET}/incoming/fixtures/a%20b.json", ETAG)
    transport.return_value.close.assert_called_once()


def test_technical_failure_propagates_without_payload(monkeypatch):
    engine = Mock()
    monkeypatch.setattr(worker, "local_engine", lambda: engine)
    monkeypatch.setattr(worker, "consume", Mock(side_effect=RuntimeError("private")))
    with pytest.raises(RuntimeError, match="^Local ETL delivery failed$") as caught:
        worker.lambda_handler(notification(), None)
    assert caught.value.__suppress_context__
    engine.dispose.assert_called_once()
