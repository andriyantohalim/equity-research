# Opt-in research diagnostics

Debug examines execution; feedback examines quality and prepares local engineering records. Neither grants data access or changes regulatory policy. Do not expose raw prompts, private traces, account IDs, paths, issuer names, source URLs or credentials in shared diagnostics. Missing evidence stays unknown; no local receipt authenticates a host.

## Run after an actual research session

Use the selected qualified Python. All output files must be new and outside the installed package.

```sh
python scripts/debug_cli.py configure --mode both --host copilot --scope report --format pdf --out /tmp/qa-config.json
python scripts/debug_cli.py collect --config /tmp/qa-config.json --input SNAPSHOT --directory REPORT_DIR --configuration REQUEST --out /tmp/qa-record.json
python scripts/debug_cli.py archive --record /tmp/qa-record.json --out /tmp/equity-research-diagnostics.zip
python scripts/debug_cli.py verify-archive --archive /tmp/equity-research-diagnostics.zip
python scripts/debug_cli.py draft-issues --record /tmp/qa-record.json --out /tmp/issue-drafts.json
```

For advanced reports add --pending and --reply with the actual local records; pass --evidence for the original evidence bundle. These files are private local inputs and never copied to the ZIP. For analytical sessions choose --scope session with repeatable --command values. For diagnosis without artifacts choose --scope host_only; no claim of engine execution. Debug collects evidence and timings; feedback also recomputes selected checks and creates a scorecard; both enables both paths. No automatic rerun, market-data retrieval, upload or GitHub API write.

Optional --trace accepts a JSON array of actual caller-observed events with exact fields stage, kind, name, outcome, duration_ms (integer or null). Stage: policy, skill_loading, runtime, acquisition, validation, analysis, acknowledgement, export, review or delivery. Kind: skill, tool or stage. Name: actual installed skill, allowlisted tool alias from debug_trace.py, or stage name. Outcome: pass, fail, blocked, partial, not_run or unknown. Omit unseen events. Do not translate generic narration into evidence. Timings of past host operations are caller-recorded; only local diagnostic elapsed times are measured by this CLI. No private host log access or model profiling is assumed.

The archive contains allowlisted environment and configuration enums, structured trace, local checks, scorecard, defect inventory, review codes and manifest. It contains no raw prompt, report, source values, URLs, acknowledgement, raw trace or path. Hashes detect accidental modification, not authenticated authorship. Review the archive before sharing. Issue drafts and proposed synthetic regression specifications are separate local files. Obtain explicit approval before any issue submission.

Observed-check score is a mechanical diagnostic, not a research accuracy score. Report its coverage and incomplete status together; missing/blocked checks do not count as passes. PDF raster checks cannot certify layout. Independent review remains unknown. Local numerical checks only cover declared claims and selected evidence.

For each installed host, repeat the original test with the same build and selected scope; preserve actual host trace privately. Run compare-hosts with one --archive per chatgpt, codex, copilot. The comparison checks archive integrity and matching version/scope only, not authentic host invocation, exact archive identity or production qualification. Existing installed-host and release gates remain mandatory.
