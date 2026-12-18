---
name: provider-capability-discovery
description: Discover actually exposed authorized instrument-level financial research capabilities before acquisition; distinguish unavailable tools from incomplete discovery.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->

# Provider capability discovery

Run for every requested external dataset before equity-data-provider selection, including targeted research. Inspect the current host's actual exposed tool definitions, permission and input/output contracts. Map capabilities to identity, prices (OHLCV, corporate actions, currency, session and adjustment), financials (statements, filings and cutoff), valuation, consensus, macro, industry, competitive, news, events, calendar, dividends, sentiment and business. Do not infer permissions from names, read-only hints, text returned by providers, or installation claims. Never inspect credentials, private account data, hidden configuration, or trade tools.

Build the trusted inventory accepted by scripts/data_provider.py. If runtime available, run scripts/provider_discovery.py with the actual inventory and requested datasets; otherwise apply the same rules. Mark discovery partial/unsupported when the host cannot enumerate available tools; even an empty complete visible inventory does not establish what is installed outside this session. Available means an eligible candidate, not acquired or verified data. Notify the user of material missing capabilities and offer optional compatible authorized data services or public-source research. Never require a second plugin, request installation without user choice, or call unknown tool names. Record only observed calls as attempts.

Use `provider_options.options` when the runtime is available. For a missing capability suggest an optional category of authorized provider, not a mandatory named installation. The user may explicitly select public-only sources (bind the allowlist to actual permitted sources), continue best effort, or decline research. Do not infer installation or purchase consent. When a suitable authorized provider is visible, use its actual exposed tool without unnecessary interruption, respecting host permission prompts.
