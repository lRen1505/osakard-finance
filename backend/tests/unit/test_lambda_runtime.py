from zipfile import BadZipFile

import pytest

from pipelines.cloud.check_package import check_native_files

pytestmark = pytest.mark.unit
SUFFIX = ".cpython-311-x86_64-linux-gnu.so"
FILES = [module + SUFFIX for module in (
    "pydantic_core/_pydantic_core", "psycopg_binary/_psycopg", "psycopg_binary/pq",
)]


def test_lambda_native_files():
    check_native_files(FILES + ["pipelines/cloud/worker.py"])


@pytest.mark.parametrize("files", [
    FILES[1:], FILES[:-1], FILES + [FILES[0]],
    [f.replace("311", "313") for f in FILES],
    [f.replace("gnu", "musl") for f in FILES],
    [f.replace("x86_64", "aarch64") for f in FILES],
    [f.replace(SUFFIX, ".pyd") for f in FILES],
])
def test_reject_incompatible_zip(files):
    with pytest.raises(BadZipFile):
        check_native_files(files)
