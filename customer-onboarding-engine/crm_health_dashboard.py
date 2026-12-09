import csv
from pathlib import Path


BASE = Path(__file__).resolve().parent


def load_crm_data(path):
    leads = []

    with open(path, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        for row in reader:
            followup_value = (row.get("followup") or "").strip().lower()

            if followup_value == "true":
                row["followup"] = True

            elif followup_value == "false":
                row["followup"] = False

            else:
                raise ValueError(
                    f"Invalid followup value for {row.get('company')}: "
                    f"{followup_value!r}"
                )

            leads.append(row)

    return leads


# 2. REQUIRED CRM FIELDS
# Change this list to match another company's rules.

required_fields = ["company", "owner", "email"]


def calculate_kpis(leads, required_fields):
    total_sqls = len(leads)

    assigned_sqls = sum(
        1 for lead in leads if lead.get("owner")
    )

    sqls_with_followups = sum(
        1 for lead in leads if lead.get("followup")
    )

    complete_records = sum(
        1 for lead in leads
        if all(lead.get(field) for field in required_fields)
    )

    return {
        "total_sqls": total_sqls,
        "assigned_sqls": assigned_sqls,
        "sqls_with_followups": sqls_with_followups,
        "complete_records": complete_records,
        "ownership_coverage": (
            assigned_sqls / total_sqls * 100 if total_sqls else 0
        ),
        "followup_coverage": (
            sqls_with_followups / total_sqls * 100 if total_sqls else 0
        ),
        "data_completeness": (
            complete_records / total_sqls * 100 if total_sqls else 0
        ),
    }


def generate_report(leads, kpis, required_fields):
    print("\nCRM HEALTH DASHBOARD")
    print("=" * 45)

    print(f"Total SQLs: {kpis['total_sqls']}")

    print("\n--- OWNERSHIP COVERAGE ---")
    print(f"Assigned SQLs: {kpis['assigned_sqls']}")
    print(f"Ownership coverage: {kpis['ownership_coverage']:.1f}%")

    print("\n--- FOLLOW-UP COVERAGE ---")
    print(f"SQLs with follow-ups: {kpis['sqls_with_followups']}")
    print(f"Follow-up coverage: {kpis['followup_coverage']:.1f}%")

    print("\n--- REQUIRED-FIELD COMPLETENESS ---")
    print(f"Complete records: {kpis['complete_records']}")
    print(f"Data completeness: {kpis['data_completeness']:.1f}%")

    print("\n--- RECORDS NEEDING ACTION ---")

    issues_found = False

    for lead in leads:
        company = lead.get("company") or "Unknown Company"

        if not lead.get("owner"):
            print(f"{company}: Assign owner")
            issues_found = True

        if not lead.get("followup"):
            print(f"{company}: Schedule follow-up")
            issues_found = True

    if not issues_found:
        print("No ownership or follow-up issues found.")

    print("\n--- MISSING REQUIRED FIELDS ---")

    missing_fields_found = False

    for lead in leads:
        company = lead.get("company") or "Unknown Company"

        for field in required_fields:
            if not lead.get(field):
                print(f"{company}: Missing {field}")
                missing_fields_found = True

    if not missing_fields_found:
        print("All required CRM fields are complete.")

    print("\n" + "=" * 45)
    print("CRM HEALTH SUMMARY")

    print(f"Ownership coverage: {kpis['ownership_coverage']:.1f}%")
    print(f"Follow-up coverage: {kpis['followup_coverage']:.1f}%")
    print(f"Data completeness: {kpis['data_completeness']:.1f}%")

    print("=" * 45)


def main(path=BASE / "crm_leads.csv"):
    leads = load_crm_data(path)
    kpis = calculate_kpis(leads, required_fields)
    generate_report(leads, kpis, required_fields)

    return kpis


def main(path=None):
    if path is None:
        local_path = Path.cwd() / "crm_leads.csv"
        path = local_path if local_path.is_file() else BASE / "crm_leads.csv"

    leads = load_crm_data(path)
    kpis = calculate_kpis(leads, required_fields)
    generate_report(leads, kpis, required_fields)

    return kpis


if __name__ == "__main__":
    main()