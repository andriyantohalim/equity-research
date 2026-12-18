---
name: equity-reit-analysis
description: Analyze REIT FFO, AFFO, distribution coverage, occupancy, lease duration, leverage and NAV-based metrics.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->

# Analyze REIT FFO, AFFO, distribution coverage, occupancy, lease duration, leverage and NAV-based metrics.

Resolve the verified listing, cutoff, currency and sector. Read ../../references/advanced-analysis-methodology.md; use equity-data-acquisition and equity-data-validation. Reconcile FFO and AFFO with the issuer/jurisdiction, use matched unit and distribution bases, same-store NOI, occupancy and financing disclosures. Distinguish current from retrospective multiples, and appraisals from market prices; reuse sector_valuation.py for exploratory NAV and AFFO multiples. Do not impose ordinary operating-company screens. Populate advanced_analysis.reit only from dated authorized sources. Use python3 scripts/research.py advanced-analysis --input research.json --out advanced.json from the plugin root; select reit from actual results. Missing evidence stays null; never claim execution without observation. Include source IDs, basis, limitations and material risks in full research and independent review. Do not convert a diagnostic to a rating; preserve the existing DCF and publication policy.

## Chat illustration
When the host renders inline charts and validated output supports a chart, illustrate the computed findings using the host chart contract in ../../references/chat-visualization.md (run `python scripts/chat_charts.py --list` for snapshot views; `--command all --chart <id>` builds them). Chart FFO or AFFO, occupancy or leverage series from the deterministic output with matching periods and units. Chart only values from the validated snapshot or the deterministic calculation output above, omit missing values instead of plotting zero, label units, dates, basis and source IDs, and mark estimates and synthetic fixtures. Keep charts descriptive with no advice, price targets or ratings. If the host cannot render inline charts or the data supports none, use a compact sourced table and do not claim a chart was displayed.
