
from datetime import date
import csv


# ==========================================
# 1. CRM LEAD CLASS
# ==========================================

class CRMLead:
    def __init__(self, company, owner, followup):
        self.company = company
        self.owner = owner
        self.followup = followup

    def needs_owner(self):
        return self.owner == ""

    def needs_followup(self):
        return self.followup == False

    def needs_attention(self):
        return self.needs_owner() or self.needs_followup()

    def is_overdue(self, due_date, completed):
        return due_date < date.today() and not completed


# ==========================================
# 2. CREATE SAMPLE CRM LEADS
# ==========================================

lead1 = CRMLead("NovaCloud", "Alex", True)
lead2 = CRMLead("Apex Analytics", "", False)
lead3 = CRMLead("BrightTech", "Sam", False)

print(lead1.company)
print(lead1.owner)
print(lead2.company)
print(lead2.owner)

print(lead1.needs_owner())
print(lead2.needs_owner())

print("NovaCloud needs attention:", lead1.needs_attention())
print("Apex Analytics needs attention:", lead2.needs_attention())
print("BrightTech needs attention:", lead3.needs_attention())


# ==========================================
# 3. CHECK MULTIPLE LEADS
# ==========================================

leads = [lead1, lead2, lead3]

for lead in leads:
    if lead.needs_attention():
        print(f"Action required: {lead.company}")


# ==========================================
# 4. CALCULATE CRM HEALTH KPIs
# ==========================================

attention_count = 0

for lead in leads:
    if lead.needs_attention():
        attention_count += 1

print(f"Total leads: {len(leads)}")
print(f"Leads needing attention: {attention_count}")

if len(leads) > 0:
    percentage = (attention_count / len(leads)) * 100
else:
    percentage = 0

print(f"Leads needing attention: {percentage:.1f}%")


# ==========================================
# 5. LOAD CRM LEADS FROM CSV
# ==========================================

def load_leads(filename):
    leads = []

    with open(filename, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        for row in reader:
            company = row["company"]
            owner = row["owner"]
            followup_text = row["followup"].strip().lower()

            if followup_text == "true":
                followup = True
            elif followup_text == "false":
                followup = False
            else:
                raise ValueError(
                    f"Invalid followup value for {company}: {followup_text}"
                )

            lead = CRMLead(company, owner, followup)
            leads.append(lead)

    return leads


# ==========================================
# 6. ANALYZE CSV CRM LEADS
# ==========================================

def parse_date(date_text):
    return date.fromisoformat(date_text)

csv_leads = load_leads("crm_leads.csv")

print("Total CSV leads:", len(csv_leads))

for lead in csv_leads:
    if lead.needs_attention():
        print("CSV action required:", lead.company)

csv_attention_count = 0

for lead in csv_leads:
    if lead.needs_attention():
        csv_attention_count += 1

if len(csv_leads) > 0:
    csv_attention_percentage = (
        csv_attention_count / len(csv_leads)
    ) * 100
else:
    csv_attention_percentage = 0

print(f"CSV leads needing attention: {csv_attention_count}")
print(f"CSV attention rate: {csv_attention_percentage:.1f}%")


# ==========================================
# 7. CHECK OVERDUE FOLLOW-UPS
# ==========================================

print("\n--- OVERDUE FOLLOW-UP CHECK ---")

print("NovaCloud overdue:", lead1.is_overdue(date(2026, 11, 30), True))

print("Apex Analytics overdue:", lead2.is_overdue(date(2026, 11, 30), False))

print("BrightTech overdue:", lead3.is_overdue(date(2026, 12, 5), False))

print("\n--- CSV OVERDUE FOLLOW-UPS ---")

with open("crm_leads.csv", "r", newline="", encoding="utf-8-sig") as file:
    reader = csv.DictReader(file)

    for row in reader:
        due_date = parse_date(row["followup_due_date"])
        completed = row["completed"].strip().lower() == "true"

        if due_date < date.today() and not completed:
            print("Overdue:", row["company"])