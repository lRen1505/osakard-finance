
import pytest
from unittest.mock import MagicMock, patch
from sqlalchemy.orm import Session

from backend.app.models import Bank
from backend.app.services.bank_service import BankService


@pytest.mark.unit
@patch("backend.app.services.bank_service.BankRepository", autospec=True)
def test_get_all_banks_returns_banks(mock_repository_class):
    # Arrange
    mock_db = MagicMock(spec=Session)
    mock_repository = mock_repository_class.return_value

    expected_banks = [
        Bank(
            bank_id=1,
            name="Test Bank Alpha",
            slug="test-bank-alpha",
            is_active=True
        ),
        Bank(
            bank_id=2,
            name="Test Bank Beta",
            slug="test-bank-beta",
            is_active=True
        )
    ]

    mock_repository.get_all.return_value = expected_banks
    service = BankService(mock_db)

    # Act
    result = service.get_all_banks()

    # Assert
    assert result == expected_banks
    mock_repository_class.assert_called_once_with(mock_db)
    mock_repository.get_all.assert_called_once_with()


@pytest.mark.unit
@patch("backend.app.services.bank_service.BankRepository", autospec=True)
def test_get_all_banks_returns_empty_list(mock_repository_class):
    # Arrange
    mock_db = MagicMock(spec=Session)
    mock_repository = mock_repository_class.return_value

    mock_repository.get_all.return_value = []
    service = BankService(mock_db)

    # Act
    result = service.get_all_banks()

    # Assert
    assert result == []
    mock_repository_class.assert_called_once_with(mock_db)
    mock_repository.get_all.assert_called_once_with()


@pytest.mark.unit
@patch("backend.app.services.bank_service.BankRepository", autospec=True)
def test_get_bank_by_id_returns_bank(mock_repository_class):
    # Arrange
    mock_db = MagicMock(spec=Session)
    mock_repository = mock_repository_class.return_value

    expected_bank = Bank(
        bank_id=1,
        name="Test Bank Alpha",
        slug="test-bank-alpha",
        is_active=True
    )

    mock_repository.get_by_id.return_value = expected_bank
    service = BankService(mock_db)

    # Act
    result = service.get_bank_by_id(1)

    # Assert
    assert result is expected_bank
    mock_repository_class.assert_called_once_with(mock_db)
    mock_repository.get_by_id.assert_called_once_with(1)


@pytest.mark.unit
@patch("backend.app.services.bank_service.BankRepository", autospec=True)
def test_get_bank_by_id_returns_none(mock_repository_class):
    # Arrange
    mock_db = MagicMock(spec=Session)
    mock_repository = mock_repository_class.return_value

    mock_repository.get_by_id.return_value = None
    service = BankService(mock_db)

    # Act
    result = service.get_bank_by_id(99999)

    # Assert
    assert result is None
    mock_repository_class.assert_called_once_with(mock_db)
    mock_repository.get_by_id.assert_called_once_with(99999)
