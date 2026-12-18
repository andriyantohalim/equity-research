---
name: market-regime-analysis
description: Assess US market regime, benchmark and issuer sensitivities, macro correlations and announcement event studies with sourced time-series evidence.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->

# Market regime analysis
Read ../../references/economic-indicators.md, ../../references/macro-correlation-methodology.md and ../../references/event-study-methodology.md. Use point-in-time macro data and authorized index or clearly labeled ETF proxy data. Run python scripts/market_regime.py --input macro.json --out regime.json; explain illustrative GDP growth/core PCE thresholds, staleness, unknown regime, and why not an official recession model. Discuss unemployment, claims, credit conditions, yield curve and policy counterevidence separately.
Run scripts/macro_correlation.py for each supported factor and benchmark with explicitly aligned changes/surprises and returns. Run scripts/macro_event_study.py for supplied verified sessions and releases. Report sample sizes, window, return basis, missing data, descriptive association and limitations; compare S&P 500, Nasdaq-100, Dow, Russell 2000, sector and company as relevant. If supported show heatmap with unavailable cells blank, no fabricated numbers. Use same cutoff, avoid look-ahead, overlap and causal claims. No automatic feed, prediction or standalone rating. If data/runtime unavailable return partial/blocked and explain.

## Chat illustration
When the host renders inline charts and validated output supports a chart, illustrate the computed findings using the host chart contract in ../../references/chat-visualization.md (run `python scripts/chat_charts.py --list` for snapshot views; `--command all --chart <id>` builds them). Chart the verified benchmark sensitivity or correlation series with its sample, window and basis. Chart only values from the validated snapshot or the deterministic calculation output above, omit missing values instead of plotting zero, label units, dates, basis and source IDs, and mark estimates and synthetic fixtures. Keep charts descriptive with no advice, price targets or ratings. If the host cannot render inline charts or the data supports none, use a compact sourced table and do not claim a chart was displayed.
