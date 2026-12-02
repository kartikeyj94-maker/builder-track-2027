
import subprocess
import sys

print("=" * 45)
print("CRM HEALTH & PIPELINE HYGIENE REPORT")
print("=" * 45)

print("\n1. LEAD HEALTH & OVERDUE FOLLOW-UPS")

subprocess.run(
    [sys.executable, "oop_practice.py"],
    check=True
)

print("\n2. PIPELINE STALE-DEAL REPORT")

subprocess.run(
    [sys.executable, "stale_deals.py"],
    check=True
)

print("\n" + "=" * 45)
print("CRM HEALTH REPORT COMPLETE")
print("=" * 45)
