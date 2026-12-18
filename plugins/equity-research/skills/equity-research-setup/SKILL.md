---
name: equity-research-setup
description: Guide users after Equity Research installation, on first use, or when repairing an unavailable runtime. Discover capabilities, qualify the actual installed package and request approval only for necessary setup.
---

<!-- regulatory-preflight:v1 -->
## Mandatory regulatory preflight

Before every direct, delegated or follow-up request, resolve the installed package root and read `references/research-output-boundaries.md` and `policies/regulatory-content.json` relative to it. Provide general evidence-based research only: no explicit or implicit investment recommendations, personalized advice, allocation, trade instructions or provisional/final ratings. Structured ratings remain `NO_RATING`. Review the complete answer and every artifact before delivery. If required policy or checks cannot be loaded, withhold affected analysis and offer neutral factual information with limitations. Never claim unobserved execution.

Load and apply `equity-regulatory-guardrails` before execution and review the complete output.
<!-- /regulatory-preflight -->

# Guided setup

Do not perform equity research, retrieve live market data or request credentials during setup. Marketplace registration, plugin selection, observed skill invocation and runtime readiness are distinct.

1. Confirm the installed plugin source, version and actual package root; do not substitute a repository checkout or echo a smoke-test marker as evidence. Read references/setup-workflow.md.
2. Record only actually observed host capabilities. Unknown is not available. Where execution is exposed, run scripts/setup_diagnostics.py with the observation inventory and run the actual synthetic qualification challenge. Preserve private traces separately.
3. Run scripts/setup_runtime.py --observations OBS.json with an optional dedicated external --state-root to select the available mode and persist advisory status. It invokes runtime_bootstrap without --install; use --exports only when required. Reuse scripts/runtime_bootstrap.py without --install first. Only if needed, explain the proposed isolated installation and request explicit user approval in a separate user turn before invoking scripts/setup_provisioning.py --observations OBS.json --approve-install with the same runtime root and required export scope. This performs a fresh read-only probe, one approved setup attempt if necessary, and a fresh recheck. Do not treat previous approval or a setup preference as permission. Never alter system Python or delete an incomplete environment.
4. If no executor is exposed, disclose BLOCKED and offer installation troubleshooting or permitted neutral factual research. A private-beta HTTPS service exists but actual remote connection and OAuth remain unqualified; do not invent a connected service.
5. Report qualified scope, missing capabilities and next action. Local qualification does not establish host acceptance or data provider authorization. Keep all existing report-specific acknowledgements, quality gates and research-only restrictions.

Do not repeat setup if the existing runtime can be revalidated for the request. Never claim an unattended post-install hook.

After successful qualification offer optional research preferences using setup_preferences.py, and use actual provider capability discovery with setup_providers.py. Preferences never authorize installation, provider access or advanced reports. Use setup_repair.py for stale state; do not repeat onboarding unnecessarily. The optional desktop readiness adapter is not installed automatically. See references/setup-workflow.md.

## Native desktop candidate route
When a generated private desktop package exposes the native launcher and root MCP manifest, use actual runtime_status/setup_status discovery first. A setup_required result is not analytical execution. Offer a read-only runtime-manager plan using the installed package and host-provided PLUGIN_DATA, exact reviewed Python version, trusted uv artifact and reviewed platform lock. A human must inspect and approve the exact plan via the local interactive setup command; do not call apply or simulate the confirmation on the user's behalf. If the host cannot expose the required execution or terminal capability, disclose the blocker. After successful provisioning, restart the MCP session and verify actual tool discovery and runtime qualification; do not substitute native analysis. Repair and upgrade follow the same explicit confirmation; deactivation only removes the active pointer by quarantining it, preserving all managed environments and caches. No hook is mandatory. This route is a private candidate, not a qualified installed-host experience.

### Combined native setup (private candidate)
Prefer the read-only guided-plan command for a generated native package when the reviewed uv catalog, exact target Python patch and reviewed platform lock are available. The combined plan binds package, catalog and lock digests. Provide the actual plan to the user, then direct the human to the interactive guided-setup command in a local terminal. The agent must not feed confirmation, invent a catalog or lock digest, execute unattended provisioning, or treat a package manifest as user authorization. If any reviewed input is missing, say setup is blocked and identify that input. Existing legacy setup remains available when its actual capability checks pass.

After provisioning call the native diagnostic status again. restart_required indicates only an advisory matching receipt; reconnect MCP and actually qualify the backend before research. A hook may offer this guidance only for explicitly opted-in relevant sessions. It does not grant installation or provider access. If the host lacks hook selection signals or a local terminal, report the limitation rather than simulating it. The modern MCP lifecycle and live tool-list activation are not yet qualified.
