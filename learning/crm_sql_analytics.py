import sqlite3
from datetime import date
from pathlib import Path


SCHEMA_PATH = Path(__file__).with_name("crm_sql_schema.sql")


def create_database():
    connection = sqlite3.connect(":memory:")
    connection.row_factory = sqlite3.Row
    connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
    return connection


def calculate_revenue_metrics(connection):
    result = connection.execute("""
        SELECT
            COUNT(*) AS opportunity_count,
            COALESCE(SUM(amount), 0) AS total_value,

            COALESCE(SUM(
                CASE WHEN stage = 'Closed Won'
                THEN amount ELSE 0 END
            ), 0) AS closed_won_revenue,

            COALESCE(SUM(
                CASE WHEN stage IN ('Proposal', 'Negotiation')
                THEN amount ELSE 0 END
            ), 0) AS open_pipeline

        FROM opportunities
    """).fetchone()

    return dict(result)


def find_overdue_opportunities(connection, as_of_date):
    if type(as_of_date) is not date:
        raise ValueError("as_of_date must be a date")

    results = connection.execute("""
        SELECT opportunity_id, company_id, stage, amount, close_date
        FROM opportunities
        WHERE stage IN ('Proposal', 'Negotiation')
          AND close_date < ?
        ORDER BY close_date, opportunity_id
    """, (as_of_date.isoformat(),)).fetchall()

    return [dict(row) for row in results]


def main(as_of_date=None):
    if as_of_date is None:
        as_of_date = date.today()

    connection = create_database()

    try:
        print("CRM REVENUE ANALYTICS")
        print("Reporting date:", as_of_date)
        print(calculate_revenue_metrics(connection))

        overdue = find_overdue_opportunities(
            connection, as_of_date
        )

        print("Overdue opportunities:", len(overdue))

        for opportunity in overdue:
            print(opportunity)

    finally:
        connection.close()


if __name__ == "__main__":
    main()