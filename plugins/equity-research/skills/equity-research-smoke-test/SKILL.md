---
name: equity-research-smoke-test
description: Verify that the Equity Research plugin is installed and its shared skill loads. Use only when asked to smoke test, check plugin readiness, or run equity-research-smoke-test.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Apply the boundary locally without another skill or external calls; preserve the exact smoke marker.
<!-- /regulatory-preflight -->

# Equity Research smoke test

This is an installation check, not a financial analysis.

When explicitly invoked, reply with exactly this line:

EQUITY_RESEARCH_PLUGIN_READY

Do not call external tools, fetch market data, make investment recommendations, or claim that any research functionality has been implemented.
