"""Local-only transport. No default SDK session, proxies, or redirects."""

import os
from http.client import HTTPConnection
from ipaddress import IPv4Address, IPv4Network
from socket import gethostbyname
from urllib.parse import quote

from sqlalchemy import URL, create_engine
from sqlalchemy.pool import NullPool

from pipelines.cloud.events import BUCKET, MAX_SIZE, ObjectRef


def local_address() -> str:
    mode = os.environ["OSAKARD_LOCAL_MODE"]
    if mode == "host":
        return "127.0.0.1"
    if mode == "docker":
        address = IPv4Address(gethostbyname("host.docker.internal"))
        if any(address in IPv4Network(net) for net in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")):
            return str(address)
    raise RuntimeError("Local mode unavailable")


def signed_headers(host: str, path: str, etag: str) -> dict:
    from botocore.auth import S3SigV4Auth
    from botocore.awsrequest import AWSRequest
    from botocore.credentials import Credentials

    request = AWSRequest(method="GET", url=f"http://{host}:4566{path}",
                         headers={"If-Match": f'"{etag}"'})
    S3SigV4Auth(Credentials("test", "test"), "s3", "us-east-1").add_auth(request)
    return dict(request.headers)


def read_object(ref: ObjectRef) -> bytes:
    host = local_address()
    path = f"/{BUCKET}/{quote(ref.key)}"
    headers = signed_headers(host, path, ref.etag)
    connection = HTTPConnection(host, 4566, timeout=4)
    try:
        connection.request("GET", path, headers=headers)
        response = connection.getresponse()
        if response.status != 200 or response.getheader("ETag", "").strip('"') != ref.etag:
            raise RuntimeError("Object unavailable or replaced")
        payload = response.read(MAX_SIZE + 1)
        if not payload or len(payload) > MAX_SIZE or (ref.size is not None and ref.size != len(payload)):
            raise ValueError("Object length mismatch")
        return payload
    finally:
        connection.close()


def local_engine():
    if any(key.startswith("PG") for key in os.environ):
        raise RuntimeError("Inherited libpq settings are not allowed")
    host = local_address()
    password = os.environ["OSAKARD_TEST_PASSWORD"]
    if not password:
        raise RuntimeError("Missing local password")
    url = URL.create("postgresql+psycopg", host=host, port=55432, database="osakard_test",
                     username="postgres", password=password)
    return create_engine(url, poolclass=NullPool, hide_parameters=True, connect_args={
        "hostaddr": host, "sslmode": "disable", "connect_timeout": 3,
        "options": "-c lock_timeout=3000 -c statement_timeout=8000",
    })
