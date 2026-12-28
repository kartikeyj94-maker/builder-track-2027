from contextlib import closing
from datetime import date

import pytest

from salesforce_sync import create_database, synchronize
from salesforce_analytics import (
    calculate_data_quality,
    calculate_pipeline_health,
)


REPORT_DATE = date(2026, 12, 28)


def opportunity(record_id, close_date, closed=False, won=False):
    return {
        "Id": record_id,
        "Name": "Test Deal",
        "CloseDate": close_date,
        "IsClosed": closed,
        "IsWon": won,
    }


def test_empty_database():
    with closing(create_database(":memory:")) as db:
        quality = calculate_data_quality(db, "leads")
        pipeline = calculate_pipeline_health(db, REPORT_DATE)

        assert all(value == 0 for value in quality.values())
        assert all(value == 0 for value in pipeline.values())


def test_data_quality_and_zero_revenue():
    leads = [
        {
            "Id": "1",
            "Company": "Alpha",
            "Industry": "Technology",
            "NumberOfEmployees": 100,
            "AnnualRevenue": 0,
        },
        {
            "Id": "2",
            "Company": "Beta",
        },
        {
            "Id": "3",
            "Company": "Gamma",
            "Industry": " ",
            "NumberOfEmployees": 50,
            "AnnualRevenue": 1000,
        },
    ]

    with closing(create_database(":memory:")) as db:
        synchronize(db, {"leads": leads})

        assert calculate_data_quality(db, "leads") == {
            "total_records": 3,
            "missing_industry": 2,
            "missing_employees": 1,
            "missing_revenue": 1,
            "needs_enrichment": 2,
        }


def test_invalid_object():
    with closing(create_database(":memory:")) as db:
        with pytest.raises(ValueError):
            calculate_data_quality(db, "contacts")


def test_pipeline_health():
    deals = [
        opportunity("1", "2026-12-20"),
        opportunity("2", "2026-12-28"),
        opportunity("3", "2027-01-05"),
        opportunity("4", "2026-12-10", True, True),
        opportunity("5", "2026-12-15", True, False),
        opportunity("6", None),
    ]

    with closing(create_database(":memory:")) as db:
        synchronize(db, {"opportunities": deals})

        assert calculate_pipeline_health(db, REPORT_DATE) == {
            "total_opportunities": 6,
            "open_deals": 4,
            "won_deals": 1,
            "lost_deals": 1,
            "overdue_deals": 1,
            "missing_close_dates": 1,
        }


def test_invalid_reporting_date():
    with closing(create_database(":memory:")) as db:
        with pytest.raises(ValueError):
            calculate_pipeline_health(db, "2026-12-28")


def test_reporting_date_changes_result():
    deals = [opportunity("1", "2026-12-28")]

    with closing(create_database(":memory:")) as db:
        synchronize(db, {"opportunities": deals})

        assert calculate_pipeline_health(
            db, date(2026, 12, 28)
        )["overdue_deals"] == 0

        assert calculate_pipeline_health(
            db, date(2026, 12, 29)
        )["overdue_deals"] == 1