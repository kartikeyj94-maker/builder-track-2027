-- DAY 61: Advanced CRM Analytics
-- Synthetic CRM data: CTEs, CASE and pipeline concentration

-- 1. Account pipeline prioritisation

WITH account_pipeline AS (
    SELECT
        company_id,
        COUNT(*) AS open_opportunity_count,
        SUM(amount) AS open_pipeline
    FROM opportunities
    WHERE stage IN ('Proposal', 'Negotiation')
    GROUP BY company_id
)
SELECT
    c.company_name,
    ap.open_opportunity_count,
    ap.open_pipeline
FROM account_pipeline AS ap
JOIN companies AS c
    ON ap.company_id = c.company_id
WHERE ap.open_pipeline >= 25000
ORDER BY ap.open_pipeline DESC;


-- 2. Pipeline risk classification
-- Fixed reporting date for reproducibility

SELECT
    o.opportunity_id,
    c.company_name,
    o.stage,
    o.amount,
    o.close_date,
    CASE
        WHEN o.close_date < '2027-01-20' THEN 'Overdue'
        WHEN o.close_date = '2027-01-20' THEN 'Due Today'
        ELSE 'On Track'
    END AS risk_status
FROM opportunities AS o
JOIN companies AS c
    ON o.company_id = c.company_id
WHERE o.stage IN ('Proposal', 'Negotiation')
ORDER BY o.close_date ASC;


-- 3. Revenue concentration analysis

WITH account_pipeline AS (
    SELECT
        company_id,
        SUM(amount) AS open_pipeline
    FROM opportunities
    WHERE stage IN ('Proposal', 'Negotiation')
    GROUP BY company_id
),
total_pipeline AS (
    SELECT SUM(open_pipeline) AS total_open_pipeline
    FROM account_pipeline
)
SELECT
    c.company_name,
    ap.open_pipeline,
    ROUND(
        100.0 * ap.open_pipeline /
        NULLIF(tp.total_open_pipeline, 0),
        2
    ) AS pipeline_share_pct,
    CASE
        WHEN tp.total_open_pipeline = 0
            THEN 'Not Applicable'
        WHEN 100.0 * ap.open_pipeline /
            NULLIF(tp.total_open_pipeline, 0) >= 50
            THEN 'High'
        WHEN 100.0 * ap.open_pipeline /
            NULLIF(tp.total_open_pipeline, 0) >= 25
            THEN 'Medium'
        ELSE 'Low'
    END AS concentration_risk
FROM account_pipeline AS ap
CROSS JOIN total_pipeline AS tp
JOIN companies AS c
    ON ap.company_id = c.company_id
ORDER BY pipeline_share_pct DESC;