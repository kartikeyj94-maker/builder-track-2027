import sqlite3
from pathlib import Path
from contextlib import closing

from salesforce_client import (
    get_connection,
    fetch_records,
    QUERIES,
)


DB_PATH = (
    Path.home()
    / ".local/share/builder-track/salesforce.sqlite3"
)

SCHEMA = """
CREATE TABLE IF NOT EXISTS accounts (
    salesforce_id TEXT PRIMARY KEY NOT NULL,
    company_name TEXT NOT NULL,
    industry TEXT,
    employees INTEGER,
    annual_revenue TEXT
);

CREATE TABLE IF NOT EXISTS leads (
    salesforce_id TEXT PRIMARY KEY NOT NULL,
    company_name TEXT NOT NULL,
    industry TEXT,
    employees INTEGER,
    annual_revenue TEXT,
    status TEXT
);

CREATE TABLE IF NOT EXISTS opportunities (
    salesforce_id TEXT PRIMARY KEY NOT NULL,
    account_id TEXT,
    name TEXT NOT NULL,
    stage TEXT,
    amount TEXT,
    close_date TEXT,
    is_closed INTEGER NOT NULL,
    is_won INTEGER NOT NULL
);
"""

FIELD_MAPS = {
    "accounts": {
        "salesforce_id": "Id",
        "company_name": "Name",
        "industry": "Industry",
        "employees": "NumberOfEmployees",
        "annual_revenue": "AnnualRevenue",
    },
    "leads": {
        "salesforce_id": "Id",
        "company_name": "Company",
        "industry": "Industry",
        "employees": "NumberOfEmployees",
        "annual_revenue": "AnnualRevenue",
        "status": "Status",
    },
    "opportunities": {
        "salesforce_id": "Id",
        "account_id": "AccountId",
        "name": "Name",
        "stage": "StageName",
        "amount": "Amount",
        "close_date": "CloseDate",
        "is_closed": "IsClosed",
        "is_won": "IsWon",
    },
}


def create_database(path):
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.executescript(SCHEMA)
    return connection


def normalize_record(object_type, record):
    mapped = {
        column: record.get(source)
        for column, source in FIELD_MAPS[object_type].items()
    }

    if not mapped["salesforce_id"]:
        raise ValueError("Missing Salesforce record ID")

    for field in ("annual_revenue", "amount"):
        if mapped.get(field) is not None:
            mapped[field] = str(mapped[field])

    return mapped


def upsert_records(connection, object_type, records):
    columns = list(FIELD_MAPS[object_type])
    placeholders = ", ".join("?" for _ in columns)

    updates = ", ".join(
        f"{column} = excluded.{column}"
        for column in columns
        if column != "salesforce_id"
    )

    sql = f"""
        INSERT INTO {object_type} ({", ".join(columns)})
        VALUES ({placeholders})
        ON CONFLICT(salesforce_id)
        DO UPDATE SET {updates}
    """

    rows = [
        tuple(normalize_record(object_type, record).values())
        for record in records
    ]

    connection.executemany(sql, rows)


def synchronize(connection, batches):
    with connection:
        for object_type, records in batches.items():
            upsert_records(connection, object_type, records)


def record_counts(connection):
    return {
        table: connection.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]
        for table in FIELD_MAPS
    }


def main():
    instance_url, token = get_connection()

    batches = {
        object_type: fetch_records(instance_url, token, query)
        for object_type, query in QUERIES.items()
    }

    DB_PATH.parent.mkdir(parents=True, exist_ok=True, mode=0o700)

    with closing(create_database(DB_PATH)) as connection:
        synchronize(connection, batches)

        print("SALESFORCE SQLITE SYNCHRONISATION")
        print("=" * 40)

        for object_type, count in record_counts(connection).items():
            print(f"{object_type}: {count} records stored")

        print("Database:", DB_PATH)


if __name__ == "__main__":
    main()