# Changelog

## Unreleased — Windows portability fixes

- `scripts/install.ps1`: the Python 3.11/3.12 discovery probe no longer embeds double quotes, which Windows PowerShell 5.1 drops when it builds a native command line, and a launcher error on stderr no longer becomes a terminating error. Previously every probe failed, so the installer reported `Python: not found` and offered a winget install on machines that already had a supported interpreter.
- `scripts/sync_skill_policies.py`: member text is compared with CRLF normalised to LF, so `scripts/validate.py` and the repository skill-policy tests accept a Windows checkout instead of reporting a modified skill preflight.
- `scripts/export_public_snapshot.py`: `git archive` runs with `core.autocrlf=false`, so exported snapshot bytes and their recorded digests match the stored LF blobs on Windows.
- Added `.gitattributes` (`* text=auto eol=lf`, `*.png binary`) so Windows clones keep LF content; documented the Windows install, validation and local-regression commands and the observed Windows run.
- Observed on that Windows host: `scripts/local_regression.py` passed 34 of its 36 checks; `plugin_tests` hit the 1200 s check budget under the coverage tracer (the suite itself completes without coverage in 572 s on the LF checkout, 1019 s on a CRLF checkout) and `coverage_gate` then failed closed on the incomplete coverage data. The canonical manifest budget was deliberately left unchanged and the measurement is recorded in `docs/local-regression.md`.
- No change to the publication gate, policy engine, ratings or evidence scope. A local Windows developer run is not CI evidence, host acceptance or regulatory approval.

## 0.99.19 — inline chat visualization

- Deterministic standard-library `scripts/chat_charts.py` builds host-native inline chart blocks from validated snapshots and existing calculators for technical/risk, fundamental, valuation, dividend, earnings, segment, competitive and macro views, with row caps, labels and source attribution.
- Portable reference `references/chat-visualization.md`, GitHub Copilot host contract `com.github.copilot/inline-charts.md`, and chat illustration sections across analytical skills; charts stay descriptive, non-advisory and optional, with a compact table fallback when the host cannot render them.
- No new data source, rating or publication change; inline chart rendering remains host-dependent and is not host acceptance evidence.

## 0.99.18 — M147–M156

- Non-root container candidate, TLS-only private-beta Streamable HTTP, per-principal state, signed expiring artifact receipts and operational limits.
- Local host configuration candidates, cloud readiness blocker, authenticated HTTP SDK E2E, and repeated installed-host trace evidence contracts.
- Supplemental fail-closed release gate and manual Linux container qualification workflow. OAuth, durable storage, actual host acceptance and deployment remain unverified or incomplete; no v1.0 release.

## 0.99.17 — M137–M146

- Shared service and strict typed contracts, local backend, optional official MCP SDK stdio server and runtime qualification.
- Process-local sessions, immutable supplied evidence, deterministic analytics, standard scope quality review and verified report chunk retrieval.
- Unit tests and real SDK client/server subprocess PDF qualification added to CI. Remote, advanced consent, live provider and actual installed-host acceptance remain blocked or deferred.

## 0.99.16 — M127–M136

- Explicit approved local provisioning, optional preferences, provider setup planning, repair and opt-in desktop readiness adapter.
- Ordered execution states, exact calculated-claim references, package/policy-bound v2 receipts and qualified report provenance.
- Fail-closed final delivery gate and adversarial/subprocess regression coverage. No remote service, host certification or public release.

## 0.99.15 — M117–M126

- Installed host fingerprint, package content identity, manifest checks and synthetic activation challenge.
- Guided setup skill, post-install onboarding registration, first-use readiness and external advisory setup state.
- Read-only local runtime selection, explicit approval recovery, offline unit and subprocess regression tests. Remote MCP and actual installed-host acceptance remain separate.

## 0.99.14 — internal security and release candidate (not published)

- M107–M116: approved wheelhouse verification and hash-lock generation, dependency SBOM/audit evidence, runtime/developer separation, independently pinned Ed25519 review anchor, bounded archive validation, recomputed dual-runtime release evidence, manual private staging, version synchronization, static and numerical guards, and read-only repository governance.
- No wheel provenance, vulnerability audit, environment protection, production coverage, legal/licensing approval, or external installed-host acceptance is inferred. No public release, tag or branch deletion.

## 0.99.13 — internal testing and reproducibility candidate (not published)

- M97–M106: portable paths and timezone data; opt-in Windows/Linux matrix; deterministic document metadata and containers; repeat-render checks for five formats in both report paths; unified CI/local qualification, subprocess coverage, expanded trust-path inventory, failure-path regressions, measured release gaps and bounded CI evidence.
- Production targets remain 85% overall, 95% expanded critical statements and 90% expanded critical branches. A historical CI floor pass is not production coverage acceptance. Platform qualification and binary repeatability require actual observations; no external release approval is implied.

## 0.99.12 — internal runtime recovery candidate (not published)

- M87–M96: trusted interpreter bootstrap, managed runtime reuse and approval-controlled recovery, structured factual fallback, artifact scope screening, explicit delivery states, selected receipt-bound financial exhibits, cross-format consistency and synthetic delivery regression.
- Factual fallback permits Markdown/equivalent neutral chat only; no advanced report when runtime is blocked. Qualified exports preserve selected scope and existing acknowledgement and policy gates. Local evidence does not authenticate host messages, independent source review or actual installed-host acceptance.

## 0.99.11 — internal QA/debug candidate (not published)

- M77–M86: dedicated debug and feedback skills, strict local diagnostic configuration, bounded caller-recorded trace, timed local checks, mechanical scorecard, adversarial numerical/scope review, categorized defect hypotheses, allowlisted ZIP verification, issue/regression drafts and cross-host diagnostic regression.
- No automatic telemetry or external issue submission; raw reports, credentials and conversation identifiers excluded. Local diagnostic comparison does not establish installed-host acceptance or independent source verification.

## 0.99.10 — internal execution enforcement candidate (not published)

- M67–M76: mandatory host-facing preflight, unified analytical session, receipt verification, exact acknowledgement, numerical and ADR/FX reconciliation, scoped artifact delivery, primary evidence and coverage gates, installed-host delivery regression protocol.
- Local checks do not authenticate host messages or establish independent source verification. Actual desktop acceptance remains external. No regulatory relaxation.

## 0.99.9 — internal release qualification candidate (not published)

- M62–M66: 600-session synthetic fixture, ten reproducible scenarios, independent golden vectors, real five-format export qualification, fault injection and cross-host numeric regression assessment.
- Local CI and external host acceptance are distinct; no production release, provider certification or policy relaxation.

## 0.99.8 — internal cross-host candidate (not published)

- M57–M61: observed host adapter, capability negotiation, authorized adapter bindings, snapshot-bound acquisition provenance and repeated runtime acceptance evidence assessment.
- Host-specific APIs and independently observed desktop acceptance remain external; no new provider authorization or publication permission.

## 0.99.7 — internal runtime reliability candidate (not published)

- M52–M56: opt-in trusted interpreter discovery, isolated managed provisioning, synthetic execution qualification, local execution receipts and read-only recovery.
- Add unit and subprocess regression tests; external installed-host acceptance and authorized provider coverage remain separate.

## 0.99.5 — internal reliability engineering candidate (not published)

- Map skill criteria, measure branches, add curated mutation checks and synthetic golden financial vectors.
- Add shared canonical financial/price acquisition, structured skill outputs, per-case repeated evaluation, independent input reconciliation, metamorphic and fault tests.
- Add dependency handoff checks, repeated frozen company benchmarks, defect registry, reliability dashboard and stronger release criteria.
- Actual host execution, authorized live inputs, independent reviews, full critical mutation/branch targets and public release remain outstanding.

## 0.99.0 — internal release qualification candidate (not published)

- Inventory staged file rights and dependency metadata for independent licensing review; no license selected.
- Add draft privacy notice and data-flow inventory for owner review.
- Add exact-build regulatory and marketplace review packet.
- Require v2 acceptance evidence with all benchmark cases, host runs, release coverage thresholds and review hashes.
- Add local rollback plan and disable-only strategy when no approved fallback exists.
- Actual source, legal, privacy, security, visual, cross-host and beta acceptance remain outstanding. No public release or tag.

## 0.90.0 — productization development candidate (not published)

- Add capability-aware onboarding, local installation diagnostics and bounded user-facing recovery guidance.
- Add step-by-step user tutorials and hash-linked synthetic report indexes.
- Verify deterministic staging packages twice in CI and reject ambiguous portable paths.
- Add private beta feedback templates and a local issue ledger; no telemetry, public distribution or external beta acceptance.
- Numeric version follows existing host manifest validation; this is not an approved beta or v1.0 release.

## 0.24.0 — host and CI qualification development candidate (not published)

- Add observed host capability routing, snapshot-bound invocation traces and adversarial cases.
- Pin CI dependencies to verified macOS versions, add optional online dependency auditing, enforce initial statement coverage floors and isolate job workspaces.
- Add explicit Linux qualification route and local performance/usage benchmarking.
- Actual host acceptance, live data benchmarks, Linux execution and independent release review remain separate gates.

## 0.23.0 — research qualification development candidate (not published)

- Add hand-derived calculation reference tests and a frozen-snapshot benchmark runner.
- Prepare rendered PDF design evidence and independently reconcile report artifacts with canonical data.
- Add weighted report scoring with explicit critical failure overrides and independent human review.
- Real-market benchmark data, visual acceptance, host acceptance and public release remain unqualified.

## 0.21.0 — integration development candidate (not published)

- Integrate configurable research profiles, corporate developments and chart-first V3 with source-bound corporate exhibits.
- Preserve the research-only policy and separate scoped text exports from full diagnostics.
- Combined regression and independent live/host acceptance remain required.

## 0.20.0 — development candidate (not a published release)

- Standardized regulatory preflight in every skill with staging validation.
- Expanded direct-entrypoint adversarial evaluations and critical criteria reporting.
- Separated research readiness from the invariant research-only rating policy.
- Synchronized candidate metadata and corrected smoke-test instructions.
- Added explicit runtime profiles, installation approval and capability diagnostics.
- Validated package reference paths and bound host acceptance to exact package evidence.
- Added read-only repository hygiene inventory. Public distribution remains blocked pending actual tests, independent review, owner licensing decision and marketplace approval.

## 0.19.1

Prior reader-report and research completion development baseline.
