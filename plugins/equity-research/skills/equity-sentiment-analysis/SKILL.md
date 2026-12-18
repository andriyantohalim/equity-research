---
name: equity-sentiment-analysis
description: Assess investor sentiment, analyst revisions, earnings tone and market positioning separately from financial fundamentals.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->

# equity sentiment analysis

Confirm issuer, as-of date and horizon; default recent 30 days versus prior 30 if coverage permits.
- Assess analyst revisions, management tone, news tone, retail discussion, options positioning and short interest separately. Record source IDs, publication dates, observation windows, sample counts, coverage and lags. Do not invent consensus.
- Deduplicate syndicated content and repeated posts; note bot, selection and platform biases. Options activity alone is not directional evidence. Distinguish observed data from interpretation and avoid double-counting news in the thesis.
- Classify each channel bullish/neutral/bearish/mixed/unknown; present supporting and contrary evidence and confidence. Missing channels are unknown, not neutral. Do not treat sentiment as a calibrated forecast.
- Output source-linked channel table, qualitative assessment, divergence from fundamentals and valuation, limitations and coverage status. No independent investment rating.

For integrated v2 research, use canonical section_id sentiment and the qualitative handoff described in research-contract.md. Missing evidence remains unavailable or partial; never invent findings to satisfy a contract.

## Chat illustration
When the host renders inline charts and validated output supports a chart, illustrate the computed findings using the host chart contract in ../../references/chat-visualization.md (run `python scripts/chat_charts.py --list` for snapshot views; `--command all --chart <id>` builds them). Chart a sentiment series only when the scores and observations are sourced and comparable. Chart only values from the validated snapshot or the deterministic calculation output above, omit missing values instead of plotting zero, label units, dates, basis and source IDs, and mark estimates and synthetic fixtures. Keep charts descriptive with no advice, price targets or ratings. If the host cannot render inline charts or the data supports none, use a compact sourced table and do not claim a chart was displayed.
