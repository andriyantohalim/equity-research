---
name: equity-industry-analysis
description: Assess material industries and sub-industries of a verified issuer, their outlook and implications for company forecasts.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->

# Company-specific industry analysis

Read ../../references/industry-methodology.md. Resolve the issuer, as-of date, reporting segments and material exposure using ticker search, acquisition and validation as needed. For full research use the shared snapshot.
1. Define relevant markets, geographies and value chain; prioritize material revenue, profit, asset or risk exposure, including emerging segments if material. Explain exclusions.
2. Review dated historical growth and 3–5 year outlook where supported; separate observed figures, third-party forecasts and assumptions. Identify demand drivers, headwinds, supply/capacity, pricing, inventory, cycle, technology and regulation only where relevant.
3. Link each material finding to revenue, margins, capex, working capital or risk, including direction, timing, evidence and counterevidence. Send these to forecasting, competitive analysis and thesis; do not invent an industry-wide forecast or duplicate peer analysis.
4. Use comparable market scope, geography, period, currency, units and basis for calculations. Do not infer market size from issuer sales. Missing evidence is partial or blocked, not zero. No standalone rating.
5. Return a concise sourced industry overview, growth and outlook, drivers/headwinds, applicable cycle and supply-demand, technology/regulation, company impact and limitations. Use section_id industry for full research and assess coverage. Keep macro conditions and peer rankings in their respective skills.

When suitable inputs and runtime are available, import growth, cagr and supply_demand_gap from scripts/industry_metrics.py. Growth and CAGR return decimals; supply minus demand retains the original units. Record input values, dates, sources, comparable scope, calculation and result as source-linked claims. For forecast growth explicitly label the inputs as estimates. If runtime or comparable inputs are unavailable, disclose the limitation instead of claiming execution.

For integrated v2 research, use canonical section_id industry and the qualitative handoff described in research-contract.md. Missing evidence remains unavailable or partial; never invent findings to satisfy a contract.

## Chat illustration
When the host renders inline charts and validated output supports a chart, illustrate the computed findings using the host chart contract in ../../references/chat-visualization.md (run `python scripts/chat_charts.py --list` for snapshot views; `--command all --chart <id>` builds them). Chart only sourced industry series such as growth or supply-demand gaps with identical definitions and units. Chart only values from the validated snapshot or the deterministic calculation output above, omit missing values instead of plotting zero, label units, dates, basis and source IDs, and mark estimates and synthetic fixtures. Keep charts descriptive with no advice, price targets or ratings. If the host cannot render inline charts or the data supports none, use a compact sourced table and do not claim a chart was displayed.
