
# Builder Track 2027 — Learning Log

## Week 1: Python Foundations

### What I built
- hello.py
- tip_calculator.py
- unit_converter.py
- string_cleaner.py
- discount_calculator.py
- practice_functions.py

### What I learned
- Variables, input() and print()
- Functions, parameters and return
- Basic calculations and string operations
- Git commands: add, commit and push
- Running Python scripts from Terminal

### Mistakes I fixed
- Incorrect Python indentation
- Confusing print() with return
- Running scripts from the wrong directory

### Next steps
- CS50P Week 2: Loops
- Python Exercism exercises
- Build a CSV lead cleaner



## Week 2: Conditionals, Loops and CRM Data Processing

November 16–22, 2026

### What I built

- CSV lead-cleaning script.
- Basic lead qualification logic.
- Missing-field identification.
- CRM data hygiene reporting.
- Synthetic HubSpot CRM hygiene scorecard.
- CRM lifecycle-stage and property dictionary.

### What I learned

- Conditional statements: if, elif and else.
- For loops and while loops.
- Lists and dictionaries.
- Reading and processing CSV files.
- Validating CRM records.
- Translating commercial requirements into business rules.
- CRM objects, properties and lifecycle stages.
- Data ownership and mandatory-field governance.

### Practical exercises

- CS50P conditionals and loops.
- Exercism Python practice.
- Synthetic CRM data validation.
- HubSpot portal and property audit.
- CRM hygiene review using synthetic records.

### Commercial application

Explored how Python and CRM governance can improve lead
data quality, reduce manual checking and support more
consistent commercial processes.

### Completion

7/7 scheduled sessions completed through guided learning.
Independent coding proficiency was not yet established.

---

## Week 3: Exceptions, Automated Testing and ICP Scoring

November 23–29, 2026

### What I built

- Configurable B2B ICP scoring engine.
- Weighted lead qualification logic.
- Automated Python regression tests.
- GitHub Actions continuous integration.
- Clay-based company research table.
- HubSpot sales process and routing exercises.

### What I learned

- Try, except and exception handling.
- Invalid input management.
- Python libraries and modules.
- Pytest fundamentals.
- Assertions and expected outputs.
- Automated regression testing.
- Continuous integration.
- Deterministic ICP scoring.
- Firmographic segmentation.
- AI-assisted account research.
- Human-review requirements.

### Engineering practices

- Writing repeatable automated tests.
- Testing invalid and unexpected inputs.
- Diagnosing failed tests.
- Using GitHub Actions for automated verification.

### GTM tooling evidence

- Designed a HubSpot sales process and handoff rules.
- Explored outbound sequences and lead routing.
- Created a Clay research table containing 20 public
  company records.
- Configured structured Claygent research.
- Developed firmographic and AI-assisted ICP scoring.
- Introduced manual-review and research QA checks.

Clay research quality and enriched employee counts
required further manual verification.

### Completion

7/7 scheduled sessions completed through guided learning.

---

## Week 4: File Handling, Object-Oriented Programming and Git

November 30–December 6, 2026

### What I built

- Refactored CSV lead-cleaning module.
- Modular ICP scoring functions.
- Object-oriented Python practice exercises.
- CRM governance and adoption documentation.
- Synthetic HubSpot adoption and coaching scorecard.
- Expanded Clay buying-signal research.
- Standalone open-source B2B ICP scoring engine.

### What I learned

- CSV and text-file input/output.
- Regular expressions.
- Classes, objects and methods.
- Function decomposition.
- Separation of concerns.
- Reusable business logic.
- Git feature branches and pull requests.
- Code refactoring without changing expected behaviour.
- Regression testing.
- CRM adoption measurement.
- Buying-signal extraction and prioritisation.

### Bugs and issues I addressed

- AssertionError during scoring refactoring.
- NameError caused by missing variables.
- Missing Clay employee-count dependencies.
- Inconsistent firmographic research data.
- Incorrect function execution and return behaviour.

### Engineering evidence

- Five CSV regression tests passed locally and in CI.
- 20 ICP scoring tests passed before and after refactoring.
- PR #8 merged successfully.
- Post-merge GitHub Actions checks passed.
- Standalone ICP scoring engine: 25 passing tests.
- Standalone project released as v0.2.0-beta.
- Agensi marketplace listing approved.

### GTM tooling evidence

- HubSpot CRM governance SOP.
- Sales representative onboarding and training design.
- CRM adoption and coaching scorecard.
- Clay buying-signal research across 20 companies.
- Four signal categories and 14 structured research fields.
- Structural signal QA passed across all 20 accounts.

Full factual verification and positive-priority contact
discovery remained follow-up activities at this stage.

### Independent proficiency assessment

Completed the first guided technical assessment covering:

- Python functions.
- Business logic.
- Debugging.
- Edge cases.
- Conceptual understanding.

The assessment identified areas requiring further practice,
particularly blank-file coding and independent debugging.

Independent proficiency remained subject to reassessment
because AI assistance was used.

### Engineering evidence links

- [ICP refactoring PR #8](https://github.com/kartikeyj94-maker/builder-track-2027/pull/8)
- [Standalone ICP scorer](https://github.com/kartikeyj94-maker/b2b-icp-lead-scorer)
- [ICP scorer release](https://github.com/kartikeyj94-maker/b2b-icp-lead-scorer/releases/tag/v0.2.0-beta)
- [Week 4 portfolio audit](./PORTFOLIO_AUDIT_W04.md)

### Completion

7/7 scheduled sessions completed through guided learning.
Independent technical proficiency assessment remained open.

---

## Week 5: CRM Intelligence and GTM Engineering

### What I built

- Reusable HTTP API client.
- CRM data validation and deduplication.
- Configurable lead classification.
- Domain normalisation utility.
- Modular CRM Health Dashboard.
- Read-only CRM summary API design.
- HubSpot CRM transformation case study.
- Clay account and contact enrichment prototype.

### What I learned

- HTTP requests, response codes and JSON parsing.
- API timeouts and exception handling.
- Mocking external API responses.
- Configurable business rules.
- Data validation before deduplication.
- Separation of concerns.
- Parameterised tests and regression testing.
- Safe module imports.
- Working-directory and explicit file-path precedence.
- Virtual environments and dependency management.
- AI-assisted research and human-review workflows.
- Clay enrichment credit management.

### Bugs I fixed

- Invalid lead scores entering qualification logic.
- Duplicate CRM records affecting lead counts.
- Boolean and non-numeric classification thresholds.
- Malformed company domains.
- Dashboard reading the incorrect CSV.
- Duplicate main function definitions.
- Missing local FastAPI and Pydantic dependencies.

### Engineering evidence

- PRs #12–16 merged.
- 316 passing Python tests across verified repository suites.
- 85 passing targeted CRM intelligence and API client tests.
- JavaScript scoring assertions passed.
- All three GitHub Actions jobs passed.
- Automated review findings addressed through regression tests.

### GTM tooling evidence

- HubSpot: four manual qualification scenarios tested.
- HubSpot: written 30-day CRM audit and rebuild proposal.
- Clay: 20 companies researched.
- Clay: two decision-makers manually verified.
- Clay: 9.4 data credits and 16 actions consumed across
  the observed experiment window.

### Outstanding items

- HubSpot recorded walkthrough.
- Grok Bot account research exercise.
- Weekly retrospective.
- Independent technical proficiency reassessment.

### Development approach

Implementation was mentor-guided and AI-assisted.
Automated tests and personally operated demonstrations provide
implementation evidence, not independent coding proficiency.

No production deployment or live CRM integration is claimed.

---

## Week 5: Accelerated API Integration Sprint

December 11, 2026 (IST)

### What I built

- Read-only HubSpot REST API integration.
- Clay CLI and OAuth integration.
- Reusable Python integration clients.
- Company data normalisation.
- Configuration-driven ICP qualification adapter.
- Missing-evidence detection and manual-review routing.
- Dry-run CRM update previews.
- Offline end-to-end qualification pipeline.

### What I learned

- Bearer-token authentication and secure credential storage.
- OAuth-based CLI connectivity.
- Python subprocess execution and exception handling.
- External data contracts and validation.
- Search quota management.
- Mocked API and CLI testing.
- Reusing existing business logic through adapters.
- Fail-safe automation and human-review safeguards.
- CI verification and automated code review remediation.

### Engineering evidence

- 162 integration regression tests passed locally.
- 478 cumulative locally verified Python tests.
- Three live Clay company search results.
- Authenticated HubSpot company retrieval.
- PRs #18 and #19 merged.
- All three post-merge CI jobs passed.
- Three original Proofline review threads resolved.

### Bugs addressed

- Missing HubSpot country mapping.
- Malformed comma-grouped employee ranges.
- Whitespace-padded qualification inputs.
- Boolean and fractional employee counts.
- Missing qualification evidence in CRM previews.

### Limitations

Direct Clay REST authentication remains unresolved.
Clay table access is entitlement-restricted.
The end-to-end demonstration uses offline data.
No live CRM writes were executed.
A fresh independent Proofline review was not confirmed.

Implementation was guided and AI-assisted.
Independent coding proficiency remains under assessment.

### Evidence links

- [Integration PR #18](https://github.com/kartikeyj94-maker/builder-track-2027/pull/18)
- [Corrective PR #19](https://github.com/kartikeyj94-maker/builder-track-2027/pull/19)
- [Post-merge CI](https://github.com/kartikeyj94-maker/builder-track-2027/actions/runs/48641438226)
- [Integration documentation](./learning/crm-integrations/README.md)
