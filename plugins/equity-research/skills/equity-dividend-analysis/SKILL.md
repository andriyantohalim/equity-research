---
name: equity-dividend-analysis
description: Analyze common-equity cash dividends, yield, growth, capital allocation, sustainability, dividend cut risk and optional dividend discount valuation from dated evidence.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->

# Equity dividend analysis

Resolve the verified listing, share class, currency and as-of date. Use equity-data-acquisition and equity-data-validation. Read ../../references/dividend-methodology.md. Assess applicability even for non-payers; missing evidence is not proof of no dividend.

1. Collect issuer/exchange or authorized provider ordinary and special cash distributions, ex-dates, payment dates, announcements, splits and covered dates. Reconcile share basis, currency and point-in-time availability. Never use a future ex-date as trailing income. Collect current annualized regular dividend only if explicitly supported; disclose method and date.
2. Collect comparable annual and TTM common dividends paid, common earnings, CFO, capex, repurchases and equity issuance; current common shares on the same raw-price date if available. Distinguish payment-basis cash flow from ex-date per-share history. Use only complete windows for zero, yield and CAGR. Explain coverage, historical cuts and suspensions, frequency and announced policy; special dividends are not recurring.
3. Populate dividend_analysis in the shared research snapshot. Run python3 scripts/research.py dividends --input research.json --out dividends.json. Use actual output, not invented execution. Report TTM regular/total and indicated forward yield, CAGR, history, coverage and capital allocation when supported. Compare historical and peer yields only with sourced consistent date, split, currency, sector and recurring basis.
4. Evaluate sustainability: earnings/FCF payout, cash coverage, debt and refinancing, capex, cash conversion, dividend policy, dilution and buybacks. Banks: regulatory capital/CET1 and common earnings; insurers: solvency; REITs: distributable income/AFFO, DPU, gearing and refinancing; do not apply operating-company FCF rules mechanically. Non-payers: assess reinvestment/repurchase policy without penalty. Record evidence-based risk mechanisms and monitoring triggers, not an invented probability or safety score.
5. For operating companies model explicit bull/base/bear (optional severe bear) cash-flow and dividend assumptions; show shortfall and coverage. Negative FCF does not imply a certain cut. For applicable stable payers coordinate Gordon or explicit multi-stage DDM with equity-valuation; justify cost of equity and sustainable terminal growth, show sensitivity and do not average incompatible values. DDM is supplemental to the unchanged DCF rating policy.
6. Return dated source-linked findings, calculations, limits, material risks and assumptions. Include a dividend assessment in comprehensive summary, detailed section_id dividend, and thesis/counter-thesis when material. Use pass/partial/blocked/not_material coverage; lack of data is blocked/partial, not not_material. Never supply a standalone trade recommendation or claim tax-adjusted income without evidence.

Report unavailable metrics explicitly. Use gross common cash dividends only; exclude preferred, stock distributions, return of capital unless separately described and reconciled. Never add cash dividends to already total-return-adjusted price returns.

## Chat illustration
When the host renders inline charts, illustrate the validated results with `python scripts/chat_charts.py --input research.json --command dividend` from the package root and include the returned chart blocks in the reply; see ../../references/chat-visualization.md for labeling, row-limit and fallback rules. The dividend-history chart shows calendar-year regular and special DPS only from covered years. Chart only computed or sourced values, keep missing values missing (never plot zero), mark synthetic fixtures, label currency, dates, basis and source IDs, and keep charts descriptive with no advice, price targets or ratings. If the host cannot render inline charts or the builder returns no chart, use a compact sourced table and do not claim a chart was displayed.
