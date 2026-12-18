---
name: equity-economic-profit-analysis
description: Analyze NOPAT, adjusted invested capital, ROIC versus WACC, capital charge and economic profit.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->

# Analyze NOPAT, adjusted invested capital, ROIC versus WACC, capital charge and economic profit.

Resolve the verified listing, cutoff, currency and sector. Read ../../references/advanced-analysis-methodology.md; use equity-data-acquisition and equity-data-validation. Use consistent operating-company adjusted capital, source period-matched WACC assumptions and tax rate, compare ROIC-WACC spreads and economic profit across periods. Explain capital adjustments, tax treatment and source basis; do not use current WACC for old periods without labeling the assumption. Populate advanced_analysis.economic_profit only from dated authorized sources. Use python3 scripts/research.py advanced-analysis --input research.json --out advanced.json from the plugin root; select economic_profit from actual results. Missing evidence stays null; never claim execution without observation. Include source IDs, basis, limitations and material risks in full research and independent review. Do not convert a diagnostic to a rating; preserve the existing DCF and publication policy.

## Chat illustration
When the host renders inline charts and validated output supports a chart, illustrate the computed findings using the host chart contract in ../../references/chat-visualization.md (run `python scripts/chat_charts.py --list` for snapshot views; `--command all --chart <id>` builds them). Chart economic profit, invested capital or ROIC series from the deterministic output; label the conventions used. Chart only values from the validated snapshot or the deterministic calculation output above, omit missing values instead of plotting zero, label units, dates, basis and source IDs, and mark estimates and synthetic fixtures. Keep charts descriptive with no advice, price targets or ratings. If the host cannot render inline charts or the data supports none, use a compact sourced table and do not claim a chart was displayed.
