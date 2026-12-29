import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

import crm_summary_api

client = TestClient(crm_summary_api.app)


def test_default_summary():
    response = client.get("/crm/summary")

    assert response.status_code == 200
    assert response.json() == {
        "total_records": 7,
        "unique_leads": 4,
        "priority": 3,
        "manual_review": 1,
        "disqualified": 0,
        "invalid_scores": 1,
        "duplicates": 1,
        "missing_company_names": 1,
    }


def test_custom_thresholds():
    response = client.get(
        "/crm/summary",
        params={
            "priority_threshold": 90,
            "review_threshold": 60,
        },
    )

    assert response.status_code == 200
    assert response.json()["priority"] == 2
    assert response.json()["manual_review"] == 2


@pytest.mark.parametrize(
    "params",
    [
        {"priority_threshold": 50, "review_threshold": 80},
        {"priority_threshold": 105},
        {"review_threshold": -1},
        {"priority_threshold": "invalid"},
        {"priority_threshold": 80, "review_threshold": 80},
    ],
)
def test_invalid_thresholds(params):
    response = client.get("/crm/summary", params=params)

    assert response.status_code == 422


def test_empty_dataset(tmp_path, monkeypatch):
    source = tmp_path / "empty.csv"
    source.write_text("company,score\n", encoding="utf-8")

    monkeypatch.setattr(crm_summary_api, "DATA_PATH", source)

    response = client.get("/crm/summary")

    assert response.status_code == 200
    assert all(value == 0 for value in response.json().values())


def test_missing_data_source(tmp_path, monkeypatch):
    monkeypatch.setattr(
        crm_summary_api,
        "DATA_PATH",
        tmp_path / "missing.csv",
    )

    response = client.get("/crm/summary")

    assert response.status_code == 503


def test_invalid_csv_schema(tmp_path, monkeypatch):
    source = tmp_path / "invalid.csv"
    source.write_text("name,revenue\nAlpha,100\n", encoding="utf-8")

    monkeypatch.setattr(crm_summary_api, "DATA_PATH", source)

    response = client.get("/crm/summary")

    assert response.status_code == 503


def test_negative_response_metric_rejected():
    with pytest.raises(ValidationError):
        crm_summary_api.CRMSummary(
            total_records=-1,
            unique_leads=0,
            priority=0,
            manual_review=0,
            disqualified=0,
            invalid_scores=0,
            duplicates=0,
            missing_company_names=0,
        )


def test_openapi_documentation():
    response = client.get("/openapi.json")

    assert response.status_code == 200
    assert "/crm/summary" in response.json()["paths"]

def test_reversed_threshold_error_message():
    response = client.get(
        "/crm/summary",
        params={
            "priority_threshold": 50,
            "review_threshold": 80,
        },
    )

    assert response.status_code == 422
    assert response.json()["detail"] == (
        "Review threshold must be below priority threshold"
    )


def test_unavailable_source_hides_internal_path(
    tmp_path, monkeypatch
):
    missing = tmp_path / "private-data.csv"
    monkeypatch.setattr(crm_summary_api, "DATA_PATH", missing)

    response = client.get("/crm/summary")

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "CRM data source unavailable or invalid"
    )
    assert str(missing) not in response.text