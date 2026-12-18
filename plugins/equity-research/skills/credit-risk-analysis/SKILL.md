---
name: credit-risk-analysis
description: Assess debt maturities, liquidity stress and conditional market-based Merton distance to default using explicit sourced assumptions.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->
# Credit risk
Use financial-distress-analysis first. Review contractual maturity schedule, covenants, refinancing costs, credit ratings, available liquidity and debt seniority. Run scripts/credit_risk.py --input research.json --assumptions credit.json --out credit-result.json when sourced assumptions are available. Request contains method (merton or liquidity_stress), as_of, currency, source_ids, assumption_note, inputs matching function parameter names. Merton uses independently estimated market value and volatility of assets, default threshold, risk-free rate and horizon; do not substitute book assets or equity volatility. A risk-neutral probability is not a physical default forecast. Stress liquidity across consistent horizons, distinguish committed drawable facilities and cash from restricted balances; do not double-count operating cash and outflows. Record unavailable inputs and sector-specific limitations; no rating.

## Chat illustration
When the host renders inline charts and validated output supports a chart, illustrate the computed findings using the host chart contract in ../../references/chat-visualization.md (run `python scripts/chat_charts.py --list` for snapshot views; `--command all --chart <id>` builds them). Chart verified leverage, coverage or liquidity series or the modelled stress scenarios; label model outputs as estimates. Chart only values from the validated snapshot or the deterministic calculation output above, omit missing values instead of plotting zero, label units, dates, basis and source IDs, and mark estimates and synthetic fixtures. Keep charts descriptive with no advice, price targets or ratings. If the host cannot render inline charts or the data supports none, use a compact sourced table and do not claim a chart was displayed.
