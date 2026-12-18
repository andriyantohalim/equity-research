# Complete the research before designing the report

Run from `plugins/equity-research` after acquisition and validation:

```sh
python3 scripts/research_completion.py --input research.json --out completion.json
```

This read-only planner distinguishes not attempted, failed access, insufficient evidence,
covered and evidenced not applicable. It lists the next collection action and preserves
actual provider attempts. It does not fetch data, authorize tools or certify sources.

For a full company report collect five comparable annual periods, recent standalone
quarters, and at least 252 price sessions plus indicator warm-up. Verify dividends,
accounting fields, current shares, the market-EV bridge and a justified peer set.
Prefer filings, issuer releases and authorized structured data; use explicitly labelled
secondary sources as appropriate. Never retry denied access or bypass licensing.

The host must pursue gaps before drafting. A missing attempt is not unavailable data.
Where essential company, financial, industry, valuation or risk evidence remains absent,
deliver a factual research brief and keep limitations visible. Optional Monte Carlo,
factor or empirical macro analyses are not mandatory for a standard report. Record
research coverage, structural checks, freshness and independent review separately.
Completion never overrides the publication gate or `NO_RATING` policy.

The SEC company-facts importer now includes retained earnings, long-term debt,
receivables, net PPE, separately reported depreciation, SG&A and continuing income
when the exact supported tags exist. It also imports directly reported 10-Q flows
with 75-105-day durations, preserving filing accessions and availability dates.
Six/nine-month cash flow is never labelled a quarter, Q4 is not inferred, and
combined D&A is not substituted for depreciation. Total debt remains unknown unless
separately verified. Public-source access and source review are still host duties.

## Integrated readiness and acquisition foundation

Plan shared datasets through acquisition_plan.research_plan, select eligible tools through data_provider.plan, and use recovery_plan in acquisition_fallback with actual observed attempts. Local execution requires independently trusted adapters and validation. No bundled external MCP or live market-data feed is added. The data_quality CLI produces a structural source-linked receipt, and snapshot_receipt binds the exact snapshot to local implementation. The completion result adds `readiness` (complete_candidate, limited_brief, insufficient_evidence), `essential_gaps` and `delivery_action`. The legacy `suggested_report` layout remains standard/brief for offline diagnostics. Hosts must explain the blocker instead of delivering an empty report when evidence is insufficient. None of these receipts constitute source verification, independent review or publication approval.
