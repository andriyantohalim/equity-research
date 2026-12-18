---
name: business-analysis
description: Research an issuer's business model, segments, competitors, industry, moat, management, macro exposure, news, catalysts and risks using dated evidence.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->

# business analysis

## Inputs
Use verified ticker, as-of date and validated research data. Read ../../references/research-contract.md. When standalone, run ticker search, acquisition and validation as needed. Limit factual assertions to available evidence.

## Workflow
1. Explain products/services, customers, value chain, monetization, segment and geographic mix, operating economics and capital intensity. Compare segment figures to reported total where possible.
2. Identify 3–5 genuinely comparable peers or explain why fewer are appropriate; distinguish direct competitors from valuation peers. Compare business mix, scale, margins, growth and geography on comparable periods/currencies; do not invent market share or rank.
3. Evaluate industry structure, barriers, pricing power, switching costs, network effects, regulation, cyclicality and technology disruption. Test evidence against counterexamples; distinguish management's claims from independent facts.
4. Review leadership, incentives, governance, execution and capital allocation using proxies, filings and dated statements. No unsupported allegations.
5. Identify macro variables and transmission mechanisms (rates, FX, commodity costs, demand). Quantify exposure only when supported.
6. Review dated news and catalysts; distinguish actual event, reported interpretation and scheduled event. Avoid claiming causation from correlation. Include material adverse evidence.
7. Build a risk register with evidence, mechanism, likelihood (qualitative unless justified), impact, leading indicator and thesis invalidation trigger. Distinguish facts, assumptions and opinions.

## Output
Return business/segment overview, peer comparison, moat assessment with contrary evidence, management/governance, macro/news/catalyst timeline, risk register and source-linked claims. Record missing data and confidence rationale. Save narrative as sections in research.json (see contract); numeric tables must use sourced observations, not guesses. Do not issue trade instructions.

For comprehensive work delegate detailed peer benchmarking, moat and competitive strategy to equity-competitive-analysis. Retain business model, segment overview and market context; avoid duplicating or independently altering peer statistics.

Delegate detailed issuer-relevant industry outlook, supply/demand, cycle and growth drivers to equity-industry-analysis in comprehensive research; retain issuer business model and segment exposure. Do not duplicate competitive or macro analysis.

For integrated v2 research, use canonical section_id business and the qualitative handoff described in research-contract.md. Missing evidence remains unavailable or partial; never invent findings to satisfy a contract.

## Chat illustration
When the host renders inline charts, illustrate the validated results with `python scripts/chat_charts.py --input research.json --command segments` from the package root and include the returned chart blocks in the reply; see ../../references/chat-visualization.md for labeling, row-limit and fallback rules. Use --command segments when business_segments data is supplied; segment bars are reported revenue for the latest period, not estimates. Chart only computed or sourced values, keep missing values missing (never plot zero), mark synthetic fixtures, label currency, dates, basis and source IDs, and keep charts descriptive with no advice, price targets or ratings. If the host cannot render inline charts or the builder returns no chart, use a compact sourced table and do not claim a chart was displayed.
