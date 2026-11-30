import re

with open("messy_leads.txt", "r") as file:
    leads = file.readlines()

for lead in leads:
    numbers = re.findall(r"\d+", lead)

    if numbers:
        print("Employees:", numbers[0])
    else:
        print("Employees: Missing")