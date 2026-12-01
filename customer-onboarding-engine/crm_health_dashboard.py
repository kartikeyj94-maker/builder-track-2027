import csv

# ==================================================
# CRM HEALTH DASHBOARD — VERSION 1.0
# Reusable CRM Data Quality & Sales Operations Tool
# Week 4, Day 3 | Builder Track 2027
# ==================================================

# 1. LOAD CRM DATA FROM CSV


leads = []

with open("crm_leads.csv", "r", newline="", encoding="utf-8-sig") as file:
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

# 2. REQUIRED CRM FIELDS
# Change this list to match another company's rules.

required_fields = ["company", "owner", "email"]


# 3. CALCULATE CRM KPIs

total_sqls = len(leads)

assigned_sqls = 0
sqls_with_followups = 0
complete_records = 0

for lead in leads:

    # KPI 1 — Ownership coverage
    if lead.get("owner"):
        assigned_sqls += 1

    # KPI 2 — Follow-up coverage
    if lead.get("followup"):
        sqls_with_followups += 1

    # KPI 3 — Required-field completeness
    if all(lead.get(field) for field in required_fields):
        complete_records += 1


# Avoid division by zero when there are no records.
if total_sqls > 0:
    ownership_coverage = (assigned_sqls / total_sqls) * 100
    followup_coverage = (sqls_with_followups / total_sqls) * 100
    data_completeness = (complete_records / total_sqls) * 100
else:
    ownership_coverage = 0
    followup_coverage = 0
    data_completeness = 0


# 4. DISPLAY DASHBOARD

print("\nCRM HEALTH DASHBOARD")
print("=" * 45)

print(f"Total SQLs: {total_sqls}")

print("\n--- OWNERSHIP COVERAGE ---")
print(f"Assigned SQLs: {assigned_sqls}")
print(f"Ownership coverage: {ownership_coverage:.1f}%")

print("\n--- FOLLOW-UP COVERAGE ---")
print(f"SQLs with follow-ups: {sqls_with_followups}")
print(f"Follow-up coverage: {followup_coverage:.1f}%")

print("\n--- REQUIRED-FIELD COMPLETENESS ---")
print(f"Complete records: {complete_records}")
print(f"Data completeness: {data_completeness:.1f}%")


# 5. ACTION-NEEDED REPORT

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


# 6. MISSING REQUIRED FIELDS REPORT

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


# 7. SUMMARY

print("\n" + "=" * 45)
print("CRM HEALTH SUMMARY")

print(f"Ownership coverage: {ownership_coverage:.1f}%")
print(f"Follow-up coverage: {followup_coverage:.1f}%")
print(f"Data completeness: {data_completeness:.1f}%")

print("=" * 45)