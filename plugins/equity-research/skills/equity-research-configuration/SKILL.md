---
name: equity-research-configuration
description: Select permitted research features and obtain report-scoped acknowledgement before advanced analysis.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->

Read ../../references/research-configuration.md and ../../policies/capability-policy.json. Follow the actual two-turn acknowledgement protocol. Use scripts/capability_gate.py for a deterministic decision when execution is available. Never infer consent, enable locked features or claim legal approval.

For advanced scope prepare the frozen request using scripts/acknowledgement_flow.py --configuration REQUEST --conversation-id LOCAL_ID --notice-turn ACTUAL_NOTICE_TURN --out NEW_PENDING. Show the actual notice and require the exact reply in a subsequent user turn. Never convert a button selection into the sentence. Use runtime_bootstrap.py with --action report and observed turn evidence, then repeat with --verify. If runtime recovery is blocked, advanced scope stays withheld even with acknowledgement.
