import pytest

from crm_health_dashboard import (
    BASE,
    load_crm_data,
    calculate_kpis,
    generate_report,
    main,
    required_fields,
)


def test_load_existing_data():
    leads = load_crm_data(BASE / "crm_leads.csv")

    assert len(leads) == 5

    assert all(
        isinstance(lead["followup"], bool)
        for lead in leads
    )


def test_existing_dashboard_kpis():
    leads = load_crm_data(BASE / "crm_leads.csv")
    kpis = calculate_kpis(leads, required_fields)

    assert kpis["total_sqls"] == 5
    assert kpis["assigned_sqls"] == 3
    assert kpis["sqls_with_followups"] == 3
    assert kpis["complete_records"] == 2
    assert kpis["ownership_coverage"] == 60
    assert kpis["followup_coverage"] == 60
    assert kpis["data_completeness"] == 40


def test_empty_dataset():
    kpis = calculate_kpis([], required_fields)

    assert kpis["total_sqls"] == 0
    assert kpis["ownership_coverage"] == 0
    assert kpis["followup_coverage"] == 0
    assert kpis["data_completeness"] == 0


def test_complete_record():
    leads = [{
        "company": "Acme",
        "owner": "Alex",
        "email": "alex@example.com",
        "followup": True,
    }]

    kpis = calculate_kpis(leads, required_fields)

    assert kpis["ownership_coverage"] == 100
    assert kpis["followup_coverage"] == 100
    assert kpis["data_completeness"] == 100


def test_invalid_followup(tmp_path):
    path = tmp_path / "invalid.csv"

    path.write_text(
        "company,owner,email,followup\n"
        "Acme,Alex,alex@example.com,unknown\n"
    )

    with pytest.raises(ValueError):
        load_crm_data(path)


def test_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_crm_data(tmp_path / "missing.csv")


def test_report_output(capsys):
    leads = load_crm_data(BASE / "crm_leads.csv")
    kpis = calculate_kpis(leads, required_fields)

    generate_report(leads, kpis, required_fields)

    output = capsys.readouterr().out

    assert "Ownership coverage: 60.0%" in output
    assert "Follow-up coverage: 60.0%" in output
    assert "Data completeness: 40.0%" in output
    assert "Orbit AI: Schedule follow-up" in output
    assert "Apex Analytics: Assign owner" in output
    assert "BrightTech: Missing email" in output


def test_main(capsys):
    kpis = main()

    assert kpis["total_sqls"] == 5
    assert "CRM HEALTH SUMMARY" in capsys.readouterr().out

def test_main_prefers_working_directory(tmp_path, monkeypatch):
    path = tmp_path / "crm_leads.csv"

    path.write_text(
        "company,owner,email,followup\n"
        "Acme,Alex,alex@example.com,true\n"
    )

    monkeypatch.chdir(tmp_path)

    kpis = main()

    assert kpis["total_sqls"] == 1
    assert kpis["ownership_coverage"] == 100


def test_main_falls_back_to_bundled_csv(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    kpis = main()

    assert kpis["total_sqls"] == 5
    assert kpis["ownership_coverage"] == 60


def test_main_explicit_path_takes_priority(tmp_path, monkeypatch):
    local_path = tmp_path / "crm_leads.csv"
    local_path.write_text(
        "company,owner,email,followup\n"
        "Acme,Alex,alex@example.com,true\n"
    )

    explicit_path = tmp_path / "custom.csv"
    explicit_path.write_text(
        "company,owner,email,followup\n"
        "Beta,,,false\n"
    )

    monkeypatch.chdir(tmp_path)

    kpis = main(explicit_path)

    assert kpis["total_sqls"] == 1
    assert kpis["ownership_coverage"] == 0

from datetime import date
from crm_health_dashboard import calculate_pipeline_risk


def test_pipeline_risk_overdue():
    deals = [
        {"stage": "Proposal", "close_date": "2026-12-20"}
    ]

    result = calculate_pipeline_risk(deals, date(2026, 12, 28))

    assert result["open_deals"] == 1
    assert result["overdue_deals"] == 1


def test_pipeline_risk_exact_date():
    deals = [
        {"stage": "Proposal", "close_date": "2026-12-28"}
    ]

    result = calculate_pipeline_risk(deals, date(2026, 12, 28))

    assert result["overdue_deals"] == 0


def test_pipeline_risk_closed_deals():
    deals = [
        {"stage": "Closed Won", "close_date": "2026-12-20"},
        {"stage": "Closed Lost", "close_date": "2026-12-20"},
    ]

    result = calculate_pipeline_risk(deals, date(2026, 12, 28))

    assert result["open_deals"] == 0
    assert result["overdue_deals"] == 0


def test_pipeline_risk_missing_date():
    deals = [
        {"stage": "Negotiation", "close_date": None}
    ]

    result = calculate_pipeline_risk(deals, date(2026, 12, 28))

    assert result["missing_close_dates"] == 1
    assert result["overdue_deals"] == 0


def test_pipeline_risk_invalid_reporting_date():
    with pytest.raises(ValueError):
        calculate_pipeline_risk([], "2026-12-28")