---
name: equity-monte-carlo-valuation
description: Run reproducible conditional FCFF valuation sensitivity using sourced bounded triangular assumptions.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->

# Run reproducible conditional FCFF valuation sensitivity using sourced bounded triangular assumptions.

Resolve the verified listing, cutoff, currency and sector. Read ../../references/advanced-analysis-methodology.md; use equity-data-acquisition and equity-data-validation. Use validated base FCFF, WACC, terminal growth and equity bridge. Document low/mode/high assumptions and independent draws, keep minimum discount spread, show P5/P25/P50/P75/P95 and negative equity draw count. Not an expected return, calibrated probability or rating. Report correlation and model-risk limitations. Populate advanced_analysis.monte_carlo only from dated authorized sources. Use python3 scripts/research.py advanced-analysis --input research.json --out advanced.json from the plugin root; select monte_carlo from actual results. Missing evidence stays null; never claim execution without observation. Include source IDs, basis, limitations and material risks in full research and independent review. Do not convert a diagnostic to a rating; preserve the existing DCF and publication policy.

Monte Carlo output requires the selected advanced capability and report-scoped acknowledgement per references/research-configuration.md.

## Required runtime and scope gate (M87–M96)
Before direct or delegated analytical work execute the installed scripts/runtime_bootstrap.py; do not stop on default Python 3.9. Reuse persistent user-local runtime state; obtain explicit approval before provisioning. If blocked, do not generate a thesis, counter-thesis, conditional valuation, scenarios or Monte Carlo even after acknowledgement. Return only verified structured factual Markdown or equivalent neutral chat. For configured advanced output preserve actual exact subsequent acknowledgement and use the qualified host-facing report path. Legacy diagnostic scripts are not permission to bypass this scope or to claim host acceptance. No independent source review or authenticated consent is implied by local receipts.

## Chat illustration
When the host renders inline charts and validated output supports a chart, illustrate the computed findings using the host chart contract in ../../references/chat-visualization.md (run `python scripts/chat_charts.py --list` for snapshot views; `--command all --chart <id>` builds them). Chart the simulated value distribution or sensitivity from the deterministic output; label the simulation and assumptions as estimates. Chart only values from the validated snapshot or the deterministic calculation output above, omit missing values instead of plotting zero, label units, dates, basis and source IDs, and mark estimates and synthetic fixtures. Keep charts descriptive with no advice, price targets or ratings. If the host cannot render inline charts or the data supports none, use a compact sourced table and do not claim a chart was displayed.
