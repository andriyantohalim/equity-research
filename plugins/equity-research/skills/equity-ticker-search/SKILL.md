---
name: equity-ticker-search
description: Find and verify the exchange ticker for a publicly listed equity from a company name, ticker, or identifier. Use for equity/security lookup, not valuation or trade execution.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->

# Equity ticker search

Identify publicly listed equity securities that match the user's company name, ticker, or identifier. This is a lookup workflow, not investment analysis.

## Search and verify
Load equity-data-provider for authorized identity/reference tools and public-source fallback before searching. Do not query private account data.

1. Parse the query and preserve the user's exact spelling. Determine whether it names an issuer, ticker, or identifier.
2. Use available web/search or market-reference tools to look for matching listings. Prefer issuer investor-relations pages and official exchange or regulator records; use reputable market-data providers as corroboration. Do not treat a search-result snippet alone as confirmation.
3. Verify each candidate's issuer, ticker, exchange, and security type against a source. Distinguish ordinary/common shares from preferred shares, depositary receipts, funds, bonds, and similarly named securities. Include share class, country, or ISIN only when a source confirms it.
4. If the query is ambiguous, provide a short, sourced list of plausible matches when evidence supports one. Ask for the exchange, country, or issuer detail needed to distinguish them rather than selecting one arbitrarily.
5. If no search source is available, or available sources cannot verify a candidate, say so plainly and request a source, exchange, or other identifying detail. Never invent a ticker, listing, identifier, or source.

## Response

State the matched issuer and ticker with its exchange and security type. Cite direct source URLs and the source's publication or access date when available. Clearly label unresolved details and distinguish sourced facts from any inference. Do not provide unsourced prices, performance, valuation, or a buy/sell recommendation, and do not execute trades.

## Shared workflow contract
For downstream skills, emit security with issuer, ticker, exchange, currency, and optional share class, CIK, exchange timezone, fiscal year-end and status when verified. Record source IDs and analysis date; verify whether the listing was active on that date and distinguish delisted or renamed securities. Follow ../../references/research-contract.md. If ambiguity remains, do not emit a resolved security or start acquisition.
