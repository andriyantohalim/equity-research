---
name: economic-calendar
description: Retrieve verified US economic releases and monetary policy events, upcoming dates and actual versus consensus surprises.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->

# Economic calendar
Use official calendars: https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm, https://www.bls.gov/schedule/, https://www.bea.gov/news/schedule/full, https://www.dol.gov/newsroom/releases/ETA, https://www.eia.gov/petroleum/supply/weekly/schedule.php, Census and ISM. Retrieve through authorized host tools; never manufacture dates from usual frequency. Cover FOMC decisions/minutes/press conferences, Fed speeches, CPI/PPI/PCE, payrolls/unemployment/wages/claims, GDP, PMI, retail sales, consumer confidence and oil inventories.
Read ../../references/calendar-methodology.md; normalize sourced events to ../../schemas/event-calendar.schema.json. Run python scripts/economic_calendar.py --input calendar.json --out economic.json --days 30 --timezone Asia/Singapore (7, 30, 90 supported; use user's timezone when known). Display local and original release times, status, evidence, actual/prior/consensus and same-unit surprise where known. Explain event materiality, no fixed directional predictions. Separate upcoming, completed, cancelled and unresolved schedules. No rating. If retrieval or runtime unavailable disclose partial/blocked.
