from csv_lead_reader import validate_leads


def test_custom_thresholds_change_priority_count():
    rows = [
        {"company": "Alpha SaaS", "score": "65"},
        {"company": "Beta Health", "score": "75"},
        {"company": "Gamma Cloud", "score": "90"},
    ]

    _, default_counts = validate_leads(rows)
    _, custom_counts = validate_leads(
        rows, priority_threshold=70, review_threshold=40
    )

    assert default_counts["priority"] == 1
    assert custom_counts["priority"] == 2