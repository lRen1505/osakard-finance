"""Build an isolated Linux x86_64 Python 3.11 ZIP. Never deploy it."""

import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / ".lambda-build" / "cloud-etl.zip"
ENTITIES = ("card_version", "data_source", "etl_run", "data_quality_issue", "financial_product")


def sources():
    app = ROOT / "backend/app"
    yield app / "__init__.py"
    for folder in ("db", "api", "models", "repositories", "services", "schemas"):
        yield app / folder / "__init__.py"
    yield app / "db/base.py"
    yield app / "api/constants.py"
    for name in ("bank", "credit_card", "card_fee", "card_requirement", "card_reward",
                 "interest_rate", "reward_category", "spending_category", "waiver_rule",
                 "card_version", "data_source", "etl_run", "data_quality_issue"):
        yield app / "models" / f"{name}.py"
    for entity in ENTITIES:
        yield app / "repositories" / f"{entity}_repository.py"
        yield app / "services" / f"{entity}_service.py"
        yield app / "schemas" / f"{entity}.py"
    for name in ("catalog", "load", "cloud/worker", "cloud/local", "cloud/events"):
        yield ROOT / "pipelines" / f"{name}.py"


def assemble(dependencies: Path, output: Path):
    with ZipFile(output, "w", compression=ZIP_DEFLATED) as archive:
        for path in sources():
            archive.write(path, path.relative_to(ROOT))
        for path in sorted(dependencies.rglob("*")):
            relative = path.relative_to(dependencies)
            if path.is_file() and relative.parts[0] != "bin" and "__pycache__" not in relative.parts:
                archive.write(path, relative)


def main():
    OUTPUT.parent.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=OUTPUT.parent) as tmp:
        dependencies = Path(tmp) / "wheels"
        subprocess.run([
            sys.executable, "-m", "pip", "--isolated", "install", "--disable-pip-version-check",
            "--no-input", "--no-compile", "--target", str(dependencies), "--only-binary=:all:",
            "--platform", "manylinux2014_x86_64", "--platform", "manylinux_2_17_x86_64",
            "--implementation", "cp", "--python-version", "3.11", "--abi", "cp311",
            "-r", str(Path(__file__).with_name("requirements.txt")),
        ], check=True)
        bundle = Path(tmp) / OUTPUT.name
        assemble(dependencies, bundle)
        bundle.replace(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    main()
