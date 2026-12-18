---
name: equity-financial-health-analysis
description: Analyze financial distress, fundamental strength and earnings quality using sourced Altman Z, Piotroski F and Beneish M screens with sector and evidence limitations.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->

# Financial health and earnings quality

Resolve verified security and as-of date; load equity-data-acquisition and equity-data-validation as needed. Read ../../references/financial-health-methodology.md. Collect classification and comparable annual statements, with original filing dates, fiscal period boundaries, currency, retained earnings, EBIT, receivables, depreciation, SG&A, net PPE, long-term debt, actual equity offering evidence and fiscal-end market equity where applicable. Use only information available at as_of; reconcile overlaps with financials. Do not infer an offering from diluted shares or net repurchases. Null means unknown. Never guess a score or imply coverage from absent data.

Run python3 scripts/research.py financial-health --input research.json --out financial-health.json using validated financial_health inputs. Do not claim execution unless observed.
- Altman: use original listed-manufacturing Z or nonmanufacturing Z-double-prime (no emerging-market constant) only for suitable nonfinancial operating issuers. Show components, variant, fiscal-end equity basis and historical zone. Distress is not a probability of bankruptcy or a guarantee.
- Piotroski: show all nine signals, exact observed count and possible range. Only give full 0–9 score when all nine are known; use consecutive annual periods and actual equity offering evidence. Original study concerns high book-to-market equities; context matters.
- Beneish: eight-variable formula, explicitly labeled cash-flow TATA proxy, show each index and cutoff. Above cutoff is a reason to investigate accounting, not proof of fraud, intent or probability. Investigate receivables, sales quality, acquisitions, margins, capitalization, depreciation policy, cash conversion, debt and filing disclosures.
- Cash conversion and cash-flow accruals: use consistent income/CFO basis, explain working-capital drivers; nonpositive income makes CFO/income unavailable. Do not infer misstatement from ordinary cash timing.

Banks, insurers, REITs, other unsupported sectors: mark models not applicable and discuss regulatory capital, liquidity, funding, debt covenants and sector-appropriate metrics separately. Missing data is partial/blocked, not a negative score or a verified absence of risk. No arbitrary composite or weighting, no automatic rating changes. Include source IDs and period dates, summary, section_id financial_health, limitations, material concerns and monitoring evidence. If unresolved material concerns exist, preserve existing fail-closed review and publication policy.

## Chat illustration
When the host renders inline charts and validated output supports a chart, illustrate the computed findings using the host chart contract in ../../references/chat-visualization.md (run `python scripts/chat_charts.py --list` for snapshot views; `--command all --chart <id>` builds them). Chart Altman, Piotroski or Beneish components and history from the calculated output; scores are screens, not probabilities or ratings. Chart only values from the validated snapshot or the deterministic calculation output above, omit missing values instead of plotting zero, label units, dates, basis and source IDs, and mark estimates and synthetic fixtures. Keep charts descriptive with no advice, price targets or ratings. If the host cannot render inline charts or the data supports none, use a compact sourced table and do not claim a chart was displayed.
