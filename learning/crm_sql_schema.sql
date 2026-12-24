PRAGMA foreign_keys = ON;

CREATE TABLE companies (
    company_id INTEGER PRIMARY KEY,
    company_name TEXT NOT NULL,
    industry TEXT NOT NULL,
    country TEXT NOT NULL,
    employee_count INTEGER
);

CREATE TABLE opportunities (
    opportunity_id INTEGER PRIMARY KEY,
    company_id INTEGER NOT NULL,
    stage TEXT NOT NULL,
    amount INTEGER NOT NULL CHECK (amount >= 0),
    close_date TEXT NOT NULL,
    FOREIGN KEY (company_id)
        REFERENCES companies(company_id)
);

INSERT INTO companies VALUES
(1, 'Alpha SaaS', 'SaaS', 'USA', 150),
(2, 'Beta Health', 'Healthcare', 'India', 300),
(3, 'Gamma Cloud', 'SaaS', 'Netherlands', 220),
(4, 'Delta Finance', 'Fintech', 'UK', 500),
(5, 'Omega Tech', 'SaaS', 'Germany', 80);

INSERT INTO opportunities VALUES
(101, 1, 'Closed Won', 25000, '2026-12-01'),
(102, 1, 'Negotiation', 15000, '2027-01-15'),
(103, 2, 'Closed Won', 40000, '2026-11-15'),
(104, 2, 'Closed Lost', 10000, '2026-12-10'),
(105, 3, 'Proposal', 30000, '2027-01-20'),
(106, 3, 'Closed Won', 20000, '2026-12-05'),
(107, 4, 'Negotiation', 50000, '2027-02-01'),
(108, 4, 'Proposal', 35000, '2027-01-25');