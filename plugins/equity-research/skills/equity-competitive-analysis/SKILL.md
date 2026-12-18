---
name: equity-competitive-analysis
description: Compare issuer competitiveness, economic moat, market positioning, financial peers, strategic threats and relative valuation using dated evidence.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->

# Competitive analysis
Read ../../references/competitive-methodology.md, peer-selection.md, economic-moat.md and industry-benchmarks.md in the references directory. For standalone requests resolve issuer, date and scope; acquire and validate subject and peer evidence. For full research use the shared snapshot and coordinate business, fundamental, valuation, news, risk and thesis skills.

1. Define product, geography, customer segment, market and horizon. Separate direct rivals, substitutes, emerging rivals, suppliers/customers and valuation peers; justify inclusion and exclusion. Seek 3–5 meaningful peers where possible; do not pad the sample.
2. Gather dated filings, product evidence and independently corroborated market research. Distinguish company-wide and segment metrics, reported vs adjusted, fiscal periods, currency and source availability. Never invent market share, price, product comparisons or peer data.
3. Benchmark historical financial performance, innovation, returns and multiples on comparable bases. Use deterministic competitive calculations and existing comparables.py rather than inventing calculations. Disclose exclusions, denominators, sample size and missing observations. 
4. Evaluate moat, Five Forces, SWOT, product differentiation and competitive trajectory. Cite support and contrary evidence; use unknown where unsupported. Distinguish qualitative judgments from observed metrics.
5. Translate competitive findings into specific revenue, margin, capex and risk assumptions; communicate catalysts and invalidation triggers to valuation/risk/thesis, without mechanical ratings or trade instructions.
6. Produce a peer matrix, sourced metrics and trends, market share if available, moat/industry assessment, forward risks, confidence and limitations. Use section_id competitive for full research; include coverage and source-linked executive synthesis before review. If data or runtime is unavailable report partial; no fabricated execution or peer scores.

Run `python scripts/research.py competitive --input research.json --out competitive.json`. For charts use the existing charts/report CLI. Report peer counts, median, range and quartiles; describe historical trends only across matching scopes and definitions. Default moat output is qualitative, not a weighted radar score.

Use the industry scope and outlook from equity-industry-analysis where available. Focus on relative issuer positioning, direct rivals and moat; do not duplicate industry growth and cycle analysis.

Use verified corporate-event findings to assess segment mix, capabilities, competitor changes and potential concentration. Announced deals remain conditional; distinguish realized competitive effects from proposed benefits.

Apply peer_evidence.assess to the actual peer observations and source-linked industry drivers. Keep strategic competitors, substitutes, suppliers, customers and valuation comparables distinct. Assess demand, capacity, pricing, technology, regulation and concentration, documenting sourced non-materiality or gaps. Quantitative peer statistics require three compatible peers plus subject; never compare unmatched currencies or periods or turn a descriptive metric into an investment recommendation.

## Chat illustration
When the host renders inline charts, illustrate the validated results with `python scripts/chat_charts.py --input research.json --command competitive` from the package root and include the returned chart blocks in the reply; see ../../references/chat-visualization.md for labeling, row-limit and fallback rules. The peer bar chart is one latest unambiguous metric; describe it as a comparison, never a ranking or rating. Chart only computed or sourced values, keep missing values missing (never plot zero), mark synthetic fixtures, label currency, dates, basis and source IDs, and keep charts descriptive with no advice, price targets or ratings. If the host cannot render inline charts or the builder returns no chart, use a compact sourced table and do not claim a chart was displayed.
