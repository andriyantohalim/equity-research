# Local MCP development candidate

The shared service wraps the existing Python engines and qualified report verifier. The MCP SDK is an optional service dependency, separate from the current managed analytics dependency lock. Use an explicitly approved dedicated Python 3.11/3.12 service environment, install the reviewed analytics requirements/constraints and scripts/requirements-mcp.txt, and run scripts/equity_mcp_server.py with that interpreter. Do not install on system Python. SDK transitive dependency locking and security qualification are pending. Server is stdio only; no HTTP, remote endpoint, account authorization or automatic marketplace activation. A host-specific configuration must point to the actual installed package and trusted interpreter, never a guessed source path. Test with a real MCP client before claiming installed-host acceptance.

## Local setup and integration

From the actual installed package in a trusted dedicated environment, install both analytics requirement files with the matching runtime constraint, then install the optional scripts/requirements-mcp.txt with the same constraint. Run pip check before launching. This is an explicit administrator/user action, not automatic provisioning. The SDK is pinned at the top level; its extra transitive dependencies are not yet release-locked or audited.

Example host MCP configuration (adapt the host schema and replace BOTH placeholders with verified absolute paths):

```json
{"mcpServers":{"equity-research":{"command":"<trusted-python>","args":["<installed-package>/scripts/equity_mcp_server.py"]}}}
```

The example is not installed automatically. Do not pass credentials, shell commands or arbitrary paths as tool arguments. This single-user server creates process-private temporary sessions (16 maximum), does not persist across restarts, and serializes operations. Stop it when finished. Remote multi-user security, resource quotas, OAuth, deployment and host artifact UI are future milestones.

## Tool flow

| Tool | Purpose |
|---|---|
| runtime_status | Package identity and runtime import status; not qualification |
| qualify_runtime | Actual bundled deterministic synthetic check (optional export probe) |
| setup_status | Read-only setup guidance |
| create_research_session / get_research_session | Opaque process-local identifiers |
| ingest_research_data | One immutable canonical supplied snapshot |
| acquire_supplied_data | Combine explicit supplied financials/prices packets using existing adapter contract |
| run_research_pipeline / get_analysis_result | Run verified deterministic commands and fetch their calculated results |
| review_research | Scope-bound quality review of canonical source-linked narrative/evidence |
| generate_report / verify_report | Existing qualified report generation and independent-of-host local re-open check |
| get_report | Base64 chunks (64 KiB raw); client assembles and verifies total bytes and SHA-256 |

Only standard research scope is exposed. The advanced acknowledgement cannot be manufactured from tool arguments; advanced features are blocked pending a trusted consent channel. Existing CLI remains available for the original supported workflow. No live external provider adapter or LLM synthesis executes inside this server; hosts may supply canonical evidence and source-linked sections. Structural quality is not independent verification. All six existing qualified formats are accepted; the new protocol E2E covers PDF. Other formats retain the existing renderer/regression tests. The local receipt is unsigned. Download UI integration and automatic MCP registration require installed-host acceptance.

The CI matrix executes the canonical offline suite first (MCP test skipped when optional SDK absent), then explicitly installs the pinned SDK and reruns the actual subprocess protocol E2E. A skipped optional test alone is not MCP acceptance.
