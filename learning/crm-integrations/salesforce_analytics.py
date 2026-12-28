import argparse
import sqlite3

from datetime import date
from contextlib import closing
from salesforce_sync import DB_PATH


def calculate_data_quality(connection, object_type):
    if object_type not in ("accounts", "leads"):
        raise ValueError("Unsupported object type")

    return dict(connection.execute(f"""
        SELECT
            COUNT(*) AS total_records,

            COUNT(CASE WHEN industry IS NULL
                OR TRIM(industry) = ''
                THEN 1 END) AS missing_industry,

            COUNT(CASE WHEN employees IS NULL
                THEN 1 END) AS missing_employees,

            COUNT(CASE WHEN annual_revenue IS NULL
                OR TRIM(annual_revenue) = ''
                THEN 1 END) AS missing_revenue,

            COUNT(CASE WHEN industry IS NULL
                OR TRIM(industry) = ''
                OR employees IS NULL
                OR annual_revenue IS NULL
                OR TRIM(annual_revenue) = ''
                THEN 1 END) AS needs_enrichment

        FROM {object_type}
    """).fetchone())


def calculate_pipeline_health(connection, as_of_date):
    if type(as_of_date) is not date:
        raise ValueError("as_of_date must be a date")

    return dict(connection.execute("""
        SELECT
            COUNT(*) AS total_opportunities,

            COUNT(CASE WHEN is_closed = 0
                THEN 1 END) AS open_deals,

            COUNT(CASE WHEN is_won = 1
                THEN 1 END) AS won_deals,

            COUNT(CASE WHEN is_closed = 1 AND is_won = 0
                THEN 1 END) AS lost_deals,

            COUNT(CASE WHEN is_closed = 0
                AND close_date IS NOT NULL
                AND close_date != ''
                AND close_date < ?
                THEN 1 END) AS overdue_deals,

            COUNT(CASE WHEN is_closed = 0
                AND (close_date IS NULL OR close_date = '')
                THEN 1 END) AS missing_close_dates

        FROM opportunities
    """, (as_of_date.isoformat(),)).fetchone())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--as-of",
        type=date.fromisoformat,
        default=date.today(),
    )
    args = parser.parse_args()

    with closing(sqlite3.connect(
        DB_PATH.as_uri() + "?mode=ro", uri=True
    )) as connection:

        connection.row_factory = sqlite3.Row

        print("SALESFORCE CRM HEALTH DASHBOARD")
        print("=" * 45)
        print("Reporting date:", args.as_of)

        for object_type in ("accounts", "leads"):
            print(f"\n{object_type.upper()}")

            for key, value in calculate_data_quality(
                connection, object_type
            ).items():
                print(f"{key}: {value}")

        print("\nPIPELINE HEALTH")

        for key, value in calculate_pipeline_health(
            connection, args.as_of
        ).items():
            print(f"{key}: {value}")


if __name__ == "__main__":
    main()