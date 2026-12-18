---
name: equity-corporate-event-analysis
description: Analyze acquisitions, divestitures, layoffs, restructuring and other material corporate developments, financial transmission and observed stock price reaction using dated evidence.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->

# Corporate event analysis

Resolve issuer, currency and cutoff through equity-ticker-search. Use equity-data-provider, equity-news-analysis and equity-data-validation to retrieve dated issuer filings, investor relations, regulator notices and counterparty disclosures. Default to 30 days for targeted recent developments, 12 months for comprehensive research, extending to 36 months for ongoing material restructuring or five years for explicitly requested acquisition history. State coverage and separate rumors from confirmed developments. Do not infer completion from an announcement. Record lifecycle updates under a shared case_id and deduplicate repeated coverage.

Read ../../references/corporate-event-methodology.md. Build a source-linked ledger conforming to schemas/inputs/corporate-events.schema.json. Run python scripts/corporate_events.py --input events.json --out corporate-events.json from package root. Never claim unobserved execution. Missing observations remain absent, not zero. Report only material events and distinguish reported figures, management forecasts and scenario assumptions. For no verified events report scope and coverage, not a claim that nothing occurred. Do not issue investment ratings or trading advice. Apply full output review.

For integrated research populate the optional canonical corporate_events ledger and source-linked section_id corporate_events before validation and independent review. Use calculated outputs to inform conditional scenario assumptions, never automatic forecast changes. Preserve consistent same-period units, currency and accounting basis. Market study requires verified consecutive joint exchange sessions, stated benchmark and consistent adjustment basis. Report descriptive excess returns and overlapping events, never causation. Do not infer source verification from a successful calculator run.

## Chat illustration
When the host renders inline charts and validated output supports a chart, illustrate the computed findings using the host chart contract in ../../references/chat-visualization.md (run `python scripts/chat_charts.py --list` for snapshot views; `--command all --chart <id>` builds them). For event studies chart the verified price or return series and event dates only; do not imply a predicted reaction. Chart only values from the validated snapshot or the deterministic calculation output above, omit missing values instead of plotting zero, label units, dates, basis and source IDs, and mark estimates and synthetic fixtures. Keep charts descriptive with no advice, price targets or ratings. If the host cannot render inline charts or the data supports none, use a compact sourced table and do not claim a chart was displayed.
