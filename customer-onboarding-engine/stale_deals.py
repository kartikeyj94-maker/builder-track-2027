import csv
from datetime import date

STALE_THRESHOLD_DAYS = 14
today = date.today()

valid_stages = {
    "Discovery",
    "Proposal",
    "Negotiation",
    "Closed Won",
    "Closed Lost"
}

with open("crm_deals.csv", "r", newline="", encoding="utf-8-sig") as file:
    reader = csv.DictReader(file)

    for row in reader:
        deal = row["deal"]
        stage = row["stage"]
        last_activity = date.fromisoformat(row["last_activity_date"])

        # Validate the deal stage
        if stage not in valid_stages:
            raise ValueError(f"Invalid deal stage: {stage}")

        # Reject activity dates in the future
        if last_activity > today:
            raise ValueError(
                f"Future activity date for {deal}: {last_activity}"
            )

        # Calculate inactivity
        days_inactive = (today - last_activity).days

        # Exclude closed deals from active pipeline reporting
        if stage in {"Closed Won", "Closed Lost"}:
            continue

        if days_inactive > STALE_THRESHOLD_DAYS:
            print(f"STALE: {deal} | {days_inactive} days inactive")
        else:
            print(f"ACTIVE: {deal} | {days_inactive} days inactive")
