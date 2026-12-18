import pytest

from csv_lead_reader import (
    load_leads,
    validate_leads,
    main,
    deduplicate_leads,
    classify_lead,
    summarise_statuses
)


def test_case_insensitive_duplicates():
    clean, counts = validate_leads([{'company':' Acme ', 'score':'80'}, {'company':'ACME','score':'90'}])
    assert clean == [{'company':'Acme','score':80}]
    assert counts['duplicate'] == 1


def test_invalid_does_not_reserve_company():
    clean, counts = validate_leads([{'company':'Acme','score':''}, {'company':'acme','score':'79'}, {'company':'','score':'90'}])
    assert len(clean) == 1
    assert counts == dict(total=3, priority=0, invalid=1, duplicate=0, missing_company=1)

def test_empty():
    assert validate_leads([]) == ([], dict(total=0, priority=0, invalid=0, duplicate=0, missing_company=0))

def test_file_roundtrip(tmp_path):
    source = tmp_path / 'in.csv'
    source.write_text('company,score\nHubSpot,95\nClay,\nApollo,82\nNotion,60\nStripe,91\nHubSpot,88\n,85\n')
    output = tmp_path / 'out.csv'
    clean, counts = main(source, output)
    assert counts == dict(total=7, priority=3, invalid=1, duplicate=1, missing_company=1)
    assert load_leads(output) == [{'company':r['company'],'score':str(r['score'])} for r in clean]


def test_missing_header(tmp_path):
    path = tmp_path / 'bad.csv'
    path.write_text('name,value\nAcme,80\n')
    with pytest.raises(ValueError):
        load_leads(path)

def test_score_boundaries():
    clean, counts = validate_leads([
        {'company': 'Alpha', 'score': '-1'},
        {'company': 'Beta', 'score': '0'},
        {'company': 'Gamma', 'score': '100'},
        {'company': 'Delta', 'score': '101'},
    ])
    assert counts['total'] == 4
    assert counts['invalid'] == 2
    assert len(clean) == 2
    assert counts['priority'] == 1
    assert clean == [{'company': 'Beta', 'score': 0}, {'company': 'Gamma', 'score': 100}]

def test_keep_highest_score():
    leads = [
        {'company': 'Acme', 'score': 70},
        {'company': 'ACME', 'score': 95},
        {'company': 'acme', 'score': 85},
    ]

    assert deduplicate_leads(leads, 'highest') == [
        {'company': 'ACME', 'score': 95}
    ]


def test_keep_last_record():
    leads = [
        {'company': 'Acme', 'score': 95},
        {'company': 'ACME', 'score': 70},
    ]

    assert deduplicate_leads(leads, 'last') == [
        {'company': 'ACME', 'score': 70}
    ]


def test_invalid_strategy():
    with pytest.raises(ValueError):
        deduplicate_leads([], 'unknown')


def test_equal_scores_keep_first():
    leads = [
        {'company': 'Acme', 'score': 90},
        {'company': 'ACME', 'score': 90},
    ]

    assert deduplicate_leads(leads, 'highest') == [
        {'company': 'Acme', 'score': 90}
    ]


def test_priority_recalculation():
    clean, counts = validate_leads([
        {'company': 'Acme', 'score': '70'},
        {'company': 'ACME', 'score': '95'},
    ], strategy='highest')

    assert len(clean) == 1
    assert counts['priority'] == 1
    assert counts['duplicate'] == 1
    assert clean[0]['score'] == 95


def test_invalid_duplicate_score():
    clean, counts = validate_leads([
        {'company': 'Acme', 'score': '90'},
        {'company': 'ACME', 'score': '150'},
    ], strategy='highest')

    assert len(clean) == 1
    assert counts['invalid'] == 1
    assert counts['duplicate'] == 0
    assert clean[0]['score'] == 90

@pytest.mark.parametrize("score, expected", [
    (0, 'disqualified'),
    (49, 'disqualified'),
    (50, 'manual_review'),
    (79, 'manual_review'),
    (80, 'priority'),
    (100, 'priority'),
])
def test_classification_boundaries(score, expected):
    assert classify_lead(score) == expected


def test_custom_classification_thresholds():
    assert classify_lead(75, 70, 40) == 'priority'
    assert classify_lead(45, 70, 40) == 'manual_review'
    assert classify_lead(35, 70, 40) == 'disqualified'


@pytest.mark.parametrize("score", [-1, 101])
def test_invalid_classification_score(score):
    with pytest.raises(ValueError):
        classify_lead(score)


@pytest.mark.parametrize("priority, review", [
    (50, 80),
    (50, 50),
    (101, 50),
    (80, -1),
])
def test_invalid_thresholds(priority, review):
    with pytest.raises(ValueError):
        classify_lead(75, priority, review)


def test_custom_priority_integration():
    rows = [{'company': 'Acme', 'score': '75'}]

    _, default_counts = validate_leads(rows)
    _, custom_counts = validate_leads(
        rows, priority_threshold=70
    )

    assert default_counts['priority'] == 0
    assert custom_counts['priority'] == 1


def test_status_distribution():
    leads = [
        {'score': 95},
        {'score': 75},
        {'score': 25},
        {'score': 85},
        {'score': 60}
    ]

    assert summarise_statuses(leads) == {
        'priority': 2,
        'manual_review': 2,
        'disqualified': 1
    }


def test_empty_status_distribution():
    assert summarise_statuses([]) == {
        'priority': 0,
        'manual_review': 0,
        'disqualified': 0
    }


def test_custom_status_distribution():
    assert summarise_statuses(
        [{'score': 75}, {'score': 45}, {'score': 35}],
        priority_threshold=70,
        review_threshold=40
    ) == {
        'priority': 1,
        'manual_review': 1,
        'disqualified': 1
    }


@pytest.mark.parametrize("priority, review", [
    (80, False),
    (80, True),
    (True, 0),
    (False, 0),
    (80, "50"),
    ("80", 50),
    (80, None),
    (None, 50),
])
def test_invalid_threshold_types(priority, review):
    with pytest.raises(ValueError):
        classify_lead(25, priority, review)

    with pytest.raises(ValueError):
        validate_leads(
            [],
            priority_threshold=priority,
            review_threshold=review
        )

    with pytest.raises(ValueError):
        summarise_statuses(
            [],
            priority_threshold=priority,
            review_threshold=review
        )

def test_reject_non_integer_scores():
    rows = [
        {"company": "Acme", "score": 79.9},
        {"company": "Stripe", "score": True},
        {"company": "HubSpot", "score": 85},
        {"company": "Salesforce", "score": "90"}
    ]

    clean, counts = validate_leads(rows)

    assert len(clean) == 2
    assert counts["invalid"] == 2
    assert counts["priority"] == 2

@pytest.mark.parametrize("score", [True, False, 79.9, 80.0, "85", None])
def test_invalid_classification_score_types(score):
    with pytest.raises(ValueError):
        classify_lead(score)