---
name: equity-research-quality-review
description: Adversarially verify equity research, calculations, evidence, conditional scenarios and non-directive content before publication.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->

# equity research quality review

Review the immutable snapshot and thesis output in a separate context if supported; otherwise label a distinct adversarial self-review. Never claim independent execution without observation.
- Verify issuer, currency, latest completed session, source authenticity, citations, point-in-time availability and financial periods; reject fabricated evidence and cherry-picking.
- Recompute figures using research.py and thesis.py; check scenario assumptions, WACC/growth, share count, valuation gap and policy. Challenge both bullish and bearish conclusions, including strongest counter-thesis and invalidation conditions. Identify double counting and unresolved material risks.
- Check executive_summary claims against detailed research and sources; ensure balanced evidence, all core detailed sections, observed market EV versus DCF EV, relative valuation basis, and no fabricated or free-form ratings. Review summary before fingerprint approval, not after.
- Record PASS only if material checks actually completed; otherwise FAIL/BLOCKED with reasons. Copy exact fingerprint from thesis.py into investment_thesis.review, set mode independent/self_review, status and substantive notes. Re-run thesis.py; changed inputs invalidate approval.
- Verify final report rating and figures match reviewed output, include the immediate research conclusion and final informational disclaimers and executive-first section order, and disclose missing sources and review limitations. Structural checks do not establish factual authenticity. No trade execution.

Read ../../references/guardrail-review.md. Confirm every source capture, locator, excerpt, actual data value, material conflict, timing, stage execution, tool scope and policy before independent approval. A self-review or agent-typed PASS is not a trusted signature. A separately controlled reviewer must approve and sign the exact frozen snapshot and unsigned ledger; do not access a private signing key from the research context.

For competitive analysis independently check peer classification, exclusions and selection bias; verify normalized period, currency, accounting/metric definitions, reported vs adjusted, market share denominator, total return adjustments, sources and calculations; challenge moat evidence and counterevidence. Validate source receipts for each competitive observation, peer and strategy claim. A partial or absent dataset cannot be described as a complete benchmark. No mechanical ratings; re-review after snapshot changes.

## Financial health review
Verify model eligibility, exact variant, period and source basis, component values, missing-data behavior, historical cutoff labels and investigation of flagged risks. Beneish is a screen with a cash-flow accrual proxy, not evidence of misconduct; Altman is not a default probability; Piotroski is not a predicted return. Preserve review independence and rating gates.

For industry evidence verify issuer exposure, market scope, publication dates, comparable growth/capacity inputs, observed versus forecast labels, and transmission into scenario assumptions. Check industry coverage and actual execution, challenge counterevidence and material gaps, and ensure macro discussion is limited to relevant exposures. Do not approve unsupported forecasts or override the existing signed publication gate.

Verify supplied advanced feature scope, source definitions, dates/currency, reconciliations, cohort/sampling and assumptions. Ensure bank/REIT sector restrictions and Monte Carlo conditional framing; verify exact evidence targets and observed assessment stage. Do not authorize ratings from diagnostics.

Review the entire narrative for explicit and implicit recommendations before publication. A passing evidence review never authorizes a rating or establishes regulatory compliance.

Verify corporate-event evidence, transaction lifecycle, assumptions, cutoff, overlapping market events and potential double counting before independent review; no automatic forecast change or rating.
