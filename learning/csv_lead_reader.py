"""AI-assisted refactor of the synthetic CSV cleaning exercise."""
import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent


def load_leads(path):
    with open(path, newline='', encoding='utf-8-sig') as file:
        reader = csv.DictReader(file)
        if not {'company', 'score'}.issubset(reader.fieldnames or []):
            raise ValueError('CSV must contain company and score columns')
        return list(reader)

def validate_thresholds(priority_threshold, review_threshold):
    for threshold in (priority_threshold, review_threshold):
        if isinstance(threshold, bool):
            raise ValueError('Boolean thresholds are not allowed')

        if not isinstance(threshold, (int, float)):
            raise ValueError('Thresholds must be numeric')

    if not 0 <= review_threshold < priority_threshold <= 100:
        raise ValueError('Invalid classification thresholds')


def classify_lead(score, priority_threshold=80, review_threshold=50):
    validate_thresholds(priority_threshold, review_threshold)

    if type(score) is not int:
        raise ValueError(f"Score must be an integer, got {type(score).__name__}")
    if not 0 <= score <= 100:
        raise ValueError('Invalid lead score')

    if score >= priority_threshold:
        return 'priority'

    elif score >= review_threshold:
        return 'manual_review'

    else:
        return 'disqualified'


def deduplicate_leads(leads, strategy='first'):
    if strategy not in ('first', 'highest', 'last'):
        raise ValueError('Invalid deduplication strategy')

    unique = {}

    for lead in leads:
        key = lead['company'].strip().casefold()

        if key not in unique:
            unique[key] = lead

        elif strategy == 'highest':
            if lead['score'] > unique[key]['score']:
                unique[key] = lead

        elif strategy == 'last':
            unique[key] = lead

    return list(unique.values())

def validate_leads(
    rows,
    strategy='first',
    priority_threshold=80,
    review_threshold=50
):
    validate_thresholds(priority_threshold, review_threshold)

    counts = dict(
        total=0,
        priority=0,
        invalid=0,
        duplicate=0,
        missing_company=0
    )

    valid = []

    for row in rows:
        counts['total'] += 1

        company = (row.get('company') or '').strip()

        if not company:
            counts['missing_company'] += 1
            continue

        raw_score = row.get('score')

        if isinstance(raw_score, bool) or not isinstance(raw_score, (int, str)):
           counts['invalid'] += 1
           continue

        try:
            score = int(raw_score)
        except (ValueError, TypeError):
            counts['invalid'] += 1
            continue

        if not 0 <= score <= 100:
            counts['invalid'] += 1
            continue

        valid.append({
            'company': company,
            'score': score
        })

    clean = deduplicate_leads(valid, strategy)

    counts['duplicate'] = len(valid) - len(clean)
    counts['priority'] = sum(
        classify_lead(
            lead['score'],
            priority_threshold,
            review_threshold
        ) == 'priority'
        for lead in clean
    )
    return clean, counts

def summarise_statuses(
    leads,
    priority_threshold=80,
    review_threshold=50
):
    validate_thresholds(priority_threshold, review_threshold)

    summary = {
        'priority': 0,
        'manual_review': 0,
        'disqualified': 0
    }

    for lead in leads:
        status = classify_lead(
            lead['score'],
            priority_threshold,
            review_threshold
        )

        summary[status] += 1

    return summary


def export_leads(path, leads):
    with open(path, 'w', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=['company', 'score'])
        writer.writeheader()
        writer.writerows(leads)


def report(counts, clean):
    for label, key in [('Total priority leads', 'priority'), ('Total leads checked', 'total'), ('Invalid scores', 'invalid'), ('Missing company names', 'missing_company'), ('Duplicate records', 'duplicate')]:
        print(f'{label}: {counts[key]}')
    print(f'Validated unique leads: {len(clean)}')
    for label, denominator in [('Overall', counts['total']), ('Clean-lead', len(clean))]:
        rate = 100 * counts['priority'] / denominator if denominator else 0
        print(f'{label} qualification rate: {rate:.1f}%')


def main(input_path=BASE / 'leads.csv', output_path=BASE / 'clean_leads.csv'):
    clean, counts = validate_leads(load_leads(input_path))
    export_leads(output_path, clean)
    report(counts, clean)
    print(f'Clean leads exported to {output_path}')
    return clean, counts


if __name__ == '__main__':
    main()
