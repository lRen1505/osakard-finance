import pytest
from pydantic import ValidationError

from backend.app.schemas.catalog import CatalogFilters, ComparisonRequest

pytestmark = pytest.mark.unit


@pytest.mark.parametrize("ids", [[], [1], [1, 2, 3, 4], [2, 2], [1, True], [0, 2],
                                 [-1, 2], [1, 2**63], [1, "2"]])
def test_reject_invalid_selection(ids):
    with pytest.raises(ValidationError):
        ComparisonRequest(card_ids=ids)


@pytest.mark.parametrize("params", [
    {"max_amount": "0"}, {"currency": "USD"}, {"fee_type": "insurance", "max_amount": 5},
    {"q": "   "}, {"membership": "discounted"}, {"bank_id": 0}, {"limit": 101},
])
def test_reject_ambiguous_filters(params):
    with pytest.raises(ValidationError):
        CatalogFilters(**params)
