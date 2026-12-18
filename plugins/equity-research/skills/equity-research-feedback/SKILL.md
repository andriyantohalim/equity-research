---
name: equity-research-feedback
description: Evaluate research quality and prepare sanitized developer feedback and regression specifications.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->

# equity-research-feedback

Read ../../references/debug-qa.md. Use existing quality review and numerical validation tools; distinguish deterministic checks from human judgment. Use scripts/debug_cli.py to create a separate QA package, not a reader-facing research report. Missing evidence is not a pass. Defect hypotheses are not proven causes. Draft issue specifications locally; obtain explicit approval before external submission. No automatic telemetry or issue creation.
