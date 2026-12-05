
import pytest
from app.storage import load_customers, save_customers


def test_load_missing_file(tmp_path):
    path = tmp_path / "customers.json"

    assert load_customers(path) == {}


def test_save_and_load_customers(tmp_path):
    path = tmp_path / "customers.json"

    customers = {
        "customer-001": {
            "company": "Acme Technologies",
            "owner": "Alex Morgan",
            "contract_value_usd": 24000
        }
    }

    save_customers(customers, path)

    assert path.exists()
    assert load_customers(path) == customers


def test_update_customer_storage(tmp_path):
    path = tmp_path / "customers.json"

    save_customers({"customer-001": {"company": "Acme"}}, path)

    updated = {
        "customer-001": {"company": "Acme Technologies"},
        "customer-002": {"company": "Orbit AI"}
    }

    save_customers(updated, path)

    assert load_customers(path) == updated


def test_create_missing_directory(tmp_path):
    path = tmp_path / "nested" / "customers.json"

    save_customers({}, path)

    assert path.exists()
    assert load_customers(path) == {}


@pytest.mark.parametrize("value", [
    float("inf"),
    float("-inf"),
    float("nan"),
])
def test_invalid_numbers_preserve_existing_data(tmp_path, value):
    path = tmp_path / "customers.json"

    original = {
        "customer-001": {"contract_value_usd": 24000}
    }

    save_customers(original, path)

    invalid = {
        "customer-001": {"contract_value_usd": value}
    }

    with pytest.raises(ValueError):
        save_customers(invalid, path)

    assert load_customers(path) == original
