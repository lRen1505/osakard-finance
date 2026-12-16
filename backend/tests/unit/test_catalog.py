import json

import pytest

from pipelines.catalog import CATALOG, SOURCES, extract

pytestmark = pytest.mark.unit


def test_reviewed_snapshot():
    batch = extract(CATALOG.read_bytes())
    assert len(batch.rows) == 25
    assert not batch.rejected and not batch.duplicates
    assert {r.bank for r in batch.rows} == set(SOURCES)
    assert sum(r.monthly_spend is not None for r in batch.rows) == 16


@pytest.fixture
def sample():
    return json.loads(CATALOG.read_bytes())[0]


@pytest.mark.parametrize("changes", [
    {"bank": "other"}, {"name": "   "}, {"annual_fee": -1}, {"annual_fee": "1.123"},
    {"annual_fee": "9" * 80}, {"currency": "XXX"}, {"retrieved_at": "2099-01-01T12:00:00Z"},
    {"retrieved_at": "2020-01-01"}, {"source_url": "https://example.invalid/"},
    {"source_url": SOURCES["interbank"]}, {"unexpected": 1},
])
def test_invalid_record_is_quarantined(sample, changes):
    batch = extract(json.dumps([sample | changes]).encode())
    assert batch.rejected == ((1, "invalid_format"),)
    assert not batch.rows


def test_duplicate_amounts_and_spaces_normalized(sample):
    other = sample | {"annual_fee": sample["annual_fee"] + ".00", "name": "  " + sample["name"]}
    batch = extract(json.dumps([sample, other]).encode())
    assert batch.duplicates == 1 and len(batch.rows) == 1


def test_conflicting_duplicates_reject_both(sample):
    batch = extract(json.dumps([sample, sample | {"annual_fee": "0"}]).encode())
    assert not batch.rows
    assert batch.rejected == ((1, "duplicate_record"), (2, "duplicate_record"))
