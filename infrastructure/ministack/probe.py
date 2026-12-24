"""Run inside the isolated Lambda image. Never read database or AWS credentials."""

import http.client
import platform
import socket
import struct
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile


def main():
    if (sys.version_info[:2] != (3, 11) or sys.platform != "linux"
            or platform.machine() != "x86_64" or platform.libc_ver()[0] != "glibc"):
        raise RuntimeError("Expected Lambda Python 3.11 Linux x86_64 glibc")
    with TemporaryDirectory() as folder, ZipFile(Path("/bundle.zip")) as archive:
        archive.extractall(folder)
        sys.path.insert(0, folder)
        from pydantic_core import ArgsKwargs
        from psycopg import pq
        from pipelines.cloud.local import local_address
        from pipelines.cloud.worker import lambda_handler

        assert ArgsKwargs is not None and pq.__impl__ == "binary"
        assert "backend.app.db.database" not in sys.modules and "dotenv" not in sys.modules
        message = {"eventSource": "aws:sqs",
                   "eventSourceARN": "arn:aws:sqs:us-east-1:000000000000:osakard-etl-local",
                   "body": '{"Event":"s3:TestEvent"}'}
        assert lambda_handler({"Records": [message]}, None) == {"processed": 0}
        print("Runtime OK", platform.python_version(), platform.libc_ver(), platform.machine())
        if "--local-network" in sys.argv:
            host = local_address()
            conn = http.client.HTTPConnection(host, 4566, timeout=4)
            try:
                conn.request("GET", "/_localstack/health")
                assert conn.getresponse().status == 200
            finally:
                conn.close()
            with socket.create_connection((host, 55432), timeout=4) as sock:
                sock.sendall(struct.pack("!II", 8, 80877103))
                assert sock.recv(1) in (b"N", b"S")
            print("Local MiniStack health and PostgreSQL handshake OK")


if __name__ == "__main__":
    main()
