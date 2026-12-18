# Research output boundaries

- Use objective user-defined screening thresholds; disclose universe and exclusions.
- Use scenario inputs with provenance and sensitivity, not an expected stock price or expected realized return.
- Describe dated indicators and material risks rather than directing a trade.
- Balanced research thesis and counter-thesis must not persuade users to act. No ranking by overall investment attractiveness.
- All official output fields remain NO_RATING. Use Research Conclusion as the human-facing heading.
- Screen the entire response, all artifacts and follow-ups. Attribute third-party opinions without adopting them, and omit excerpts that cannot be safely separated from endorsement.
- Do not assume a missing policy/runtime, independent review, disclaimer or no heuristic match constitutes permission. Limit to supported objective facts or conditional calculations, or withhold.

## Required host-facing execution (M67–M76)
For analytical requests run research_preflight.py and research_session.py with the selected interpreter; report only observed results. Use qualified_report.py for scoped artifacts, then rerun the same invocation with --verify before delivery. Retain command receipts privately, never fabricate a run or substitute a handwritten renderer. For advanced scope observe the actual exact subsequent reply; a form selection is not equivalent. If unavailable or blocked, offer skills-guided preliminary factual research only, explicitly labelled. Do not claim that a local hash establishes independent source verification or authenticated host execution. The host must review the actual response and artifact before release.

### Blocked-runtime delivery
A blocked bootstrap permits only the structured factual Markdown brief or equivalent neutral chat; do not produce a thesis, counter-thesis, scenarios, conditional valuation or host-native report in other formats. Run `scripts/artifact_scope_guard.py --artifact FILE` to screen a suspected fallback; a screened candidate is not authenticated, engine-qualified, or semantic clearance. Text-only inspection cannot certify embedded images or unseen host content. Do not claim an arbitrary report is qualified because it passes a keyword screen.

### Delivery classification
Every host-facing delivery must state its actual execution classification. `runtime_ready_only` is not analysis; `withheld` means no report may be delivered; `factual_brief_created` requires the same factual fallback command with --verify before delivery (`verified_factual_brief`); `engine_artifact_created` requires qualified_report --verify (`verified_engine_artifact`). These are local evidence states, not independent review or authenticated host acceptance. A generic keyword scan or a host-generated document does not qualify. Report classifications must appear in reader-visible chat and artifacts; keep internal rating markers and private receipts separate.

## First-use readiness gate (M124)
For every analytical or artifact request, including direct specialist skills and follow-ups, check actual installed package and execution availability before analytical work. If setup has not been completed or cannot be revalidated, offer equity-research-setup. The shared policy applies to direct entry points; setup, smoke, debug and policy review must not recursively invoke setup. Pure factual lookup may stay within the existing bounded factual scope. Never present an unverified analysis as engine execution, treat previous setup as current qualification or bypass report-specific acknowledgement. If no skill is loaded, this policy cannot execute; external host evidence is required.

## Calculated claim contract (M133)
Before presenting a numeric claim as engine-calculated in host-facing analytical chat, verify the actual session and use scripts/execution_claims.py --input SNAPSHOT --session SESSION --command fundamentals --claims CLAIMS.json (repeat commands for the full session). Claims are exact command, pointer (for example /data/0/fcf), value records. Do not substitute hand calculations, unexecuted data, or a status label. Report generation continues to reconstruct and verify the scoped canonical model; a numeric match does not certify units, context, sources, semantic review or completeness. Reported source facts are not engine calculations and must remain attributed.

## Local provenance (M134–M135)
New v2 execution and qualified report receipts bind the exact installed content digest, package version, regulatory policy digest, engine digest, input and existing artifact/session/configuration evidence. Verification requires the complete ordered execution history and reopens the artifact. Prior v1 receipts are not compatible with the strengthened verification; retain them as historical evidence and regenerate from reviewed inputs if needed. These are unsigned local integrity records, not authenticated host execution or independent source certification. Do not claim verified delivery before the actual verification command succeeds.

## Final delivery gate (M136)
Before delivering a qualified report run scripts/delivery_gate.py report --input SNAPSHOT --directory REPORT_DIR --configuration REQUEST --format FORMAT, including original pending/reply/evidence inputs where applicable. It executes the existing qualified verifier, not a claimed receipt status. For a factual Markdown brief run scripts/delivery_gate.py factual --facts FACTS --bootstrap BLOCKED --artifact FILE; it reconstructs the bounded brief and checks exact bytes and scope. Missing, altered, unexecuted or substituted evidence withholds delivery. A verified local result remains unsigned and is not independently authenticated host execution. No mechanism in this package can prevent an unactivated host from independently generating content; never label that content plugin-generated.

## MCP candidate (M137–M146)
When an actual local Equity Research MCP connection is exposed, call runtime_status and qualify_runtime, then use the session/ingestion/analytics/review/report tools. Only standard research scope is available; do not send advanced acknowledgement as invented tool parameters. Use get_analysis_result for actual numbers, verify_report before retrieval, and assemble report chunks with exact byte count and SHA-256. Do not claim the host delivered a downloadable file unless it actually created one. No live provider authorization, authenticated remote execution, independent review or installed-host acceptance is established. If MCP tools are not exposed, use the existing qualified local CLI or disclose the blocked state.

## Remote delivery candidate (M150–M156)
Remote reports are signed only after local verification. Check the trusted out-of-band public key, principal/session/report binding, expiry, artifact length and hash before treating bytes as server-attested. A signature does not certify data sources, independent review, installed host acceptance or advice. Do not claim a real downloadable artifact until the host actually delivered it. The private beta bearer credential is not OAuth consent; advanced scope remains blocked.
