# Builder Track 2027

## Featured project — AI-Powered Signal-Based GTM Engine

Built an independent Proofline-inspired GTM prototype using Claygent, structured JSON, deterministic JavaScript scoring and AI-assisted outreach. Tested five accounts, identified two high-priority accounts and generated two unsent email drafts. Designed a proposed 30-account activation experiment. See the [project, prompts, scoring logic and limitations](./proofline-gtm-engine).

**Validation (30 November 2026):** 30 Python tests passed across the Quivly project; all standalone JavaScript scoring and priority assertions passed locally.

[Explore the featured project](./proofline-gtm-engine)

## Week 1 — Python Foundations

My first four programs:

- **hello.py** — Collects a name and city.
- **tip_calculator.py** — Calculates a restaurant tip.
- **unit_converter.py** — Converts Celsius to Fahrenheit.
- **string_cleaner.py** — Cleans company names.

## Week 2 — Python CSV & RevOps Automation

Built my first working CSV lead-cleaning pipeline using Python.

**What it does:**
- Reads lead records from a CSV file.
- Identifies missing company names and invalid lead scores.
- Removes duplicate companies, including differences in capitalisation.
- Classifies leads as priority or regular based on their scores.
- Calculates lead qualification rates.
- Exports cleaned records into a new CSV file.
- Uses a basic assertion to verify the validated lead count.

**Test results (synthetic data):**
- 7 input records
- 4 unique, valid leads
- 3 priority leads
- 75% clean-lead qualification rate

**Files:**
- [csv_lead_reader.py](csv_lead_reader.py) — Python validation and cleaning script.
- [leads.csv](leads.csv) — Sample input data.
- [clean_leads.csv](clean_leads.csv) — Cleaned output data.

**What I learned:** Python loops, conditionals, dictionaries, lists, sets, exception handling, CSV reading/writing, basic assertions and debugging.

Also completed two introductory Exercism Python exercises: *Hello World* and *Guido's Gorgeous Lasagna*.

**Next:** Reusable functions, automated testing, SQL and CRM automation.


## Week 2 — Customer Onboarding & Health Classification

### Quivly Customer Onboarding Engine

Built a Python-based customer onboarding automation
tool that processes multiple SaaS customer accounts
and identifies accounts requiring attention.

**Features:**

- Structured customer data processing using JSON.
- Automated onboarding progress calculation.
- Multi-customer processing using nested loops.
- Reusable Python functions and business logic.
- Rule-based customer health classification.
- Defensive programming and edge-case testing.

**Test results (synthetic customer data):**

| Customer | Progress | Health Status |
|---|---:|---|
| Acme Technologies | 75% | On track |
| Nova Health | 50% | Needs attention |
| Orbit AI | 100% | Fully onboarded |

All four progress calculation scenarios passed,
including zero-task customers.

**Technical skills:** Python, JSON, functions,
nested loops, conditional logic, debugging,
Git, GitHub and project documentation.

[View project and documentation](./quivly-onboarding-engine)

## Additional Technical Learning

- Postman API Beginner Learning Path — Completed.
- HubSpot CRM data hygiene and lifecycle governance
  — Four practical labs completed.
- CRM data validation using synthetic customer records.
- Git version control and remote synchronisation.

## Week 3 — Python Testing, ICP Scoring & GTM Automation

### Project: Configurable ICP Scoring Engine

Built a Python-based lead qualification system that scores B2B SaaS companies against configurable ICP criteria.

**What works:**
- JSON-configurable scoring based on employee count, industry, geography and buying signals.
- Automated scores from 0–100 with High, Medium and Low lead classifications.
- CSV export for importing qualified company records into HubSpot.
- 20 pytest tests covering scoring logic, qualification thresholds, boundary conditions and invalid employee-count inputs.
- GitHub Actions CI that automatically executes tests after pushes and pull requests.

**Testing and CI:**
- Created a GitHub Actions workflow using Python 3.13 and pytest.
- Deliberately introduced a failing test and verified that CI detected it.
- Corrected the test and restored the pipeline to green.
- Updated GitHub Actions dependencies for Node.js 24 compatibility.

### HubSpot CRM Lab

Configured a fictional lead qualification and review process in HubSpot.

- Created custom company properties for ICP Score, Lead Priority and ICP Review Status.
- Imported three synthetic companies with Python-generated scores.
- Configured priority views and a review task.
- Tested manual ownership and lead-review filtering.
- Documented qualification criteria, handoff rules and outbound safeguards.

*CRM imports and ownership changes were manual; direct API integration is not yet implemented.*

### Clay Research & Qualification Lab

Researched 20 public companies using Clay and Claygent.

- Structured company research and source URLs.
- Applied research quality checks and a 100-point ICP scoring model.
- Used manual-review rules for missing or conflicting data.
- Explored firmographic enrichment and research quality controls.

*Clay and HubSpot are not yet connected through an automated end-to-end integration.*

## Week 4 — File Handling, CRM Governance & Independent Development

**Status: In progress**

### Python Customer Status Tracker

Built a Python practice program that:
- Reads customer records from text files.
- Accepts filenames through command-line arguments.
- Identifies and skips malformed records.
- Counts completed customers and calculates completion percentages.
- Handles missing files and avoids division-by-zero errors.

**Test scenario:** Three fictional customers, two completed, resulting in a 66.67% completion rate. Practice scripts and datasets are currently local and not yet published.

### HubSpot CRM Governance SOP

[Documented a governance framework](./quivly-onboarding-engine/hubspot_crm_governance_sop.md) covering:
- Required CRM properties and data quality.
- Lifecycle stage entry and exit criteria.
- Sales ownership and follow-up expectations.
- Duplicate prevention and manual exception review.

## Next Milestones

- Improve independent Python development and debugging.
- Learn regular expressions and object-oriented programming.
- Refactor existing Python scripts and practise Git branches.
- Build and test HubSpot API read/write operations using fictional records.
- Connect Clay research, Python scoring and HubSpot through supported integrations.
- Add robust logging, validation and error handling.
- Develop a documented, demonstrable end-to-end GTM automation project.
