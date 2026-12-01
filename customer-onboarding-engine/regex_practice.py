
import re

with open("messy_leads.txt", "r") as file:
    leads = file.readlines()

for lead in leads:
    parts = lead.split(" - ")

    if len(parts) != 2:
        print("Invalid record:", lead.strip())
        continue

    company = parts[0]
    numbers = re.findall(r"\d+", lead)

    if numbers:
        print(f"{company} | Employees: {numbers[0]}")
    else:
        print(f"{company} | Employees: Missing")
