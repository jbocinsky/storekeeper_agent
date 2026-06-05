import os
import pytest
from dotenv import load_dotenv

from db import StoreDB
from tools import Tools

# Load environment variables from .env
load_dotenv()
PASSCODE = os.getenv("STORE_ASSISTANT_PASSCODE")


@pytest.fixture
def test_db():
    """Create an in-memory test database."""
    db = StoreDB(":memory:")
    return db


@pytest.fixture
def tools(test_db):
    """Create a Tools instance with test database."""
    return Tools(test_db)


class TestPhoneValidation:
    """Test phone number validation."""

    def test_validate_phone_with_dashes(self, tools):
        """Accept standard dash-separated format (123-456-7890)."""
        assert tools.validate_phone("123-456-7890") == True

    def test_validate_phone_with_spaces(self, tools):
        """Accept space-separated format (123 456 7890)."""
        assert tools.validate_phone("123 456 7890") == True

    def test_validate_phone_with_parentheses(self, tools):
        """Accept parenthesized area code with separators ((123) 456-7890)."""
        assert tools.validate_phone("(123) 456-7890") == True

    def test_validate_phone_with_dots(self, tools):
        """Accept dot-separated format (123.456.7890)."""
        assert tools.validate_phone("123.456.7890") == True

    def test_validate_phone_with_country_code(self, tools):
        """Accept international format with country code (+1 (123) 456-7890)."""
        assert tools.validate_phone("+1 (123) 456-7890") == True

    def test_validate_phone_invalid_too_short(self, tools):
        """Reject numbers with fewer than 10 digits."""
        assert tools.validate_phone("123-456") == False

    def test_validate_phone_invalid_no_separators(self, tools):
        """Reject plain 10 digits without separators (pattern requires separators)."""
        assert tools.validate_phone("1234567890") == False

    def test_validate_phone_invalid_letters(self, tools):
        """Reject non-numeric characters in digit positions."""
        assert tools.validate_phone("123-abc-7890") == False


class TestStoreOperations:
    """Test save and retrieve store operations."""

    def test_save_store_valid(self, tools):
        """Save a store with valid name and phone number."""
        result = tools.save_store("Walmart", "123-456-7890")
        assert result["status"] == "saved"
        assert result["name"] == "Walmart"

    def test_save_store_invalid_phone(self, tools):
        """Reject save attempt with invalid phone format."""
        result = tools.save_store("Walmart", "invalid-phone")
        assert result["error"] == "invalid_phone_format"

    def test_get_store_correct_passphrase(self, tools):
        """Retrieve store when correct passphrase is provided."""
        tools.save_store("Walmart", "123-456-7890")
        result = tools.get_store("Walmart", PASSCODE)
        assert result["name"] == "Walmart"
        assert result["phone"] == "123-456-7890"

    def test_get_store_wrong_passphrase(self, tools):
        """Deny retrieval when incorrect passphrase is provided."""
        tools.save_store("Walmart", "123-456-7890")
        result = tools.get_store("Walmart", "wrong_passcode")
        assert result["error"] == "invalid_passphrase"

    def test_get_store_not_found(self, tools):
        """Return error when attempting to retrieve non-existent store."""
        result = tools.get_store("NonExistent", PASSCODE)
        assert result["error"] == "not_found"

    def test_multiple_stores(self, tools):
        """Save and retrieve multiple stores with different phone formats."""
        tools.save_store("Walmart", "(123) 456-7890")
        tools.save_store("Target", "555.444.9999")
        result = tools.get_store("Target", PASSCODE)
        assert result["name"] == "Target"
        assert result["phone"] == "555.444.9999"
