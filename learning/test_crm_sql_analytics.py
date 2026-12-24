from datetime import date, datetime

import pytest
import sqlite3

from crm_sql_analytics import (
    create_database,
    calculate_revenue_metrics,
    find_overdue_opportunities,
)


@pytest.fixture
def connection():
    conn = create_database()
    try:
        yield conn
    finally:
        conn.close()


def test_revenue_metrics(connection):
    assert calculate_revenue_metrics(connection) == {
        "opportunity_count": 8,
        "total_value": 225000,
        "closed_won_revenue": 85000,
        "open_pipeline": 130000,
    }


@pytest.mark.parametrize("reporting_date, expected_ids", [
    (date(2026, 12, 24), []),
    (date(2027, 1, 15), []),
    (date(2027, 1, 16), [102]),
    (date(2027, 1, 26), [102, 105, 108]),
    (date(2027, 2, 2), [102, 105, 108, 107]),
])
def test_overdue_opportunities(
    connection, reporting_date, expected_ids
):
    results = find_overdue_opportunities(
        connection, reporting_date
    )

    actual_ids = [
        row["opportunity_id"] for row in results
    ]

    assert actual_ids == expected_ids


def test_closed_opportunities_excluded(connection):
    results = find_overdue_opportunities(
        connection, date(2027, 12, 31)
    )

    assert all(
        row["stage"] in ("Proposal", "Negotiation")
        for row in results
    )


def test_empty_opportunities(connection):
    connection.execute("DELETE FROM opportunities")

    assert calculate_revenue_metrics(connection) == {
        "opportunity_count": 0,
        "total_value": 0,
        "closed_won_revenue": 0,
        "open_pipeline": 0,
    }

    assert find_overdue_opportunities(
        connection, date(2027, 1, 26)
    ) == []


@pytest.mark.parametrize("invalid_date", [
    None,
    "2027-01-26",
    123,
    True,
    datetime(2027, 1, 26),
])
def test_invalid_reporting_date(connection, invalid_date):
    with pytest.raises(ValueError):
        find_overdue_opportunities(
            connection, invalid_date
        )


def test_foreign_key_integrity(connection):
    with pytest.raises(sqlite3.IntegrityError):
        connection.execute("""
            INSERT INTO opportunities
            VALUES (109, 999, 'Proposal', 5000, '2027-01-30')
        """)


def test_negative_amount_rejected(connection):
    with pytest.raises(sqlite3.IntegrityError):
        connection.execute("""
            INSERT INTO opportunities
            VALUES (109, 1, 'Proposal', -5000, '2027-01-30')
        """)