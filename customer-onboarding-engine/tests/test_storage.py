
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

def test_failed_save_removes_temporary_file(tmp_path):
    path = tmp_path / "customers.json"

    original = {
        "customer-001": {"contract_value_usd": 24000}
    }

    save_customers(original, path)

    invalid = {
        "customer-001": {
            "contract_value_usd": float("inf")
        }
    }

    with pytest.raises(ValueError):
        save_customers(invalid, path)

    assert load_customers(path) == original
    assert list(tmp_path.glob("*.tmp")) == []


def test_successful_save_removes_temporary_file(tmp_path):
    path = tmp_path / "customers.json"

    save_customers({"customer-001": {"company": "Acme"}}, path)

    assert path.exists()
    assert list(tmp_path.glob("*.tmp")) == []


def test_concurrent_storage_saves(tmp_path):
    from concurrent.futures import ThreadPoolExecutor

    path = tmp_path / "customers.json"

    records = [
        {f"customer-{i}": {"contract_value_usd": 24000}}
        for i in range(20)
    ]

    with ThreadPoolExecutor(max_workers=5) as executor:
        list(executor.map(
            lambda record: save_customers(record, path),
            records
        ))

    assert load_customers(path) in records
    assert list(tmp_path.glob("*.tmp")) == []
