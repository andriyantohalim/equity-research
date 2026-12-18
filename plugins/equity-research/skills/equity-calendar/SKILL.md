---
name: equity-calendar
description: Retrieve confirmed or estimated issuer earnings dates, calls, dividends, corporate actions and material peer catalysts.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->

# Equity calendar
Resolve verified listing and as-of with equity-ticker-search. Prefer issuer investor relations and SEC/exchange notices; authorized Nasdaq earnings calendar or consensus provider is secondary, not confirmation. Retrieve earnings release and call separately, guidance, investor day, product launch, regulatory decisions, dividend announcement/ex-date/payment, AGM, stock split and material peer earnings. Record issuer or peer identity and relevance, dates and source. Do not guess missing time; distinguish confirmed, tentative, estimated, postponed, cancelled, completed. See ../../references/calendar-methodology.md and ../../schemas/event-calendar.schema.json.
Run python scripts/equity_calendar.py --input calendar.json --out equity-events.json --days 30 --timezone Asia/Singapore (7/30/90 supported). Use user's timezone, preserve original offset, explain gaps and material financial transmission. No rating or trade instructions. If source or runtime unavailable return partial/blocked, no fabricated dates.
