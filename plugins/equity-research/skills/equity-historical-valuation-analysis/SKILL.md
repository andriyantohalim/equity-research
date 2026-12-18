---
name: equity-historical-valuation-analysis
description: Analyze sourced point-in-time historical valuation distributions and current multiple percentiles without look-ahead.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->

# Analyze sourced point-in-time historical valuation distributions and current multiple percentiles without look-ahead.

Resolve the verified listing, cutoff, currency and sector. Read ../../references/advanced-analysis-methodology.md; use equity-data-acquisition and equity-data-validation. Collect comparable dated observations of market cap, EV and FY or TTM fundamentals available on each date. Use raw regular-session observations, consistent sampling cadence, and separate banking and REIT multiples. Percentile is rank relative to prior valid observations, not an estimate of fair value. Populate advanced_analysis.valuation_history only from dated authorized sources. Use python3 scripts/research.py advanced-analysis --input research.json --out advanced.json from the plugin root; select valuation_history from actual results. Missing evidence stays null; never claim execution without observation. Include source IDs, basis, limitations and material risks in full research and independent review. Do not convert a diagnostic to a rating; preserve the existing DCF and publication policy.

## Chat illustration
When the host renders inline charts and validated output supports a chart, illustrate the computed findings using the host chart contract in ../../references/chat-visualization.md (run `python scripts/chat_charts.py --list` for snapshot views; `--command all --chart <id>` builds them). Chart the historical multiple series or percentile bands from the deterministic output with the window and peer definitions stated. Chart only values from the validated snapshot or the deterministic calculation output above, omit missing values instead of plotting zero, label units, dates, basis and source IDs, and mark estimates and synthetic fixtures. Keep charts descriptive with no advice, price targets or ratings. If the host cannot render inline charts or the data supports none, use a compact sourced table and do not claim a chart was displayed.
