
from datetime import date

def is_overdue(due_date):
    today = date.today()
    return due_date < today


lead1_due = date(2026, 11, 30)
lead2_due = date(2026, 12, 5)

print("Lead 1 overdue:", is_overdue(lead1_due))
print("Lead 2 overdue:", is_overdue(lead2_due))
