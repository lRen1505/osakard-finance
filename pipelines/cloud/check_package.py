"""Linux-only offline import and signing check for the freshly built ZIP."""

import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from zipfile import BadZipFile

from pipelines.cloud.package import OUTPUT

CHECK = """
import sys
sys.path.insert(0, sys.argv[1])
from pydantic_core import ArgsKwargs
from psycopg import pq
assert ArgsKwargs is not None and pq.__impl__ == "binary"
from pipelines.cloud.worker import lambda_handler
from pipelines.cloud.local import signed_headers
assert "backend.app.db.database" not in sys.modules
assert "dotenv" not in sys.modules
headers = signed_headers("127.0.0.1", "/osakard-raw-local/incoming/fixtures/test.json", "a"*32)
assert "Authorization" in headers and "If-Match" in headers
assert callable(lambda_handler)
"""

def check_native_files(names: list[str]) -> None:
    suffix = ".cpython-311-x86_64-linux-gnu.so"
    for module in ("pydantic_core/_pydantic_core", "psycopg_binary/_psycopg", "psycopg_binary/pq"):
        files = [name for name in names if name.startswith(module + ".") and name.endswith((".so", ".pyd"))]
        if files != [module + suffix]:
            raise BadZipFile(f"Expected exactly one Lambda Python 3.11 x86_64 glibc extension for {module}")


if __name__ == "__main__":
    with TemporaryDirectory() as tmp, ZipFile(OUTPUT) as archive:
        check_native_files(archive.namelist())
        assert not any(name.startswith(("data/", "infrastructure/", "backend/tests/"))
                       or ".env" in name.split("/") for name in archive.namelist())
        archive.extractall(tmp)
        subprocess.run([sys.executable, "-I", "-S", "-B", "-c", CHECK, tmp], check=True)
