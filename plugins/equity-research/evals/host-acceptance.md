# Cross-host acceptance protocol

Use Python 3.11/3.12 and one clean revision. Create a record:
```sh
python scripts/host_acceptance.py prepare --revision FULL_COMMIT_SHA --archive-sha256 EXACT_STAGING_ARCHIVE_SHA256 --out host-record.json
```
From the package root run scripts/evaluate.py prepare with host chatgpt, codex or copilot, exact model identifier and revision plus --archive-sha256 EXACT_STAGING_ARCHIVE_SHA256. Record concrete invocation_evidence for every case. Complete at least three fresh runs per host; record actual skill invocation evidence and independent judgments, then insert each full run object into its host record. Do not assert automatic delegation if the client does not expose it; demonstrate the documented safe fallback. Verify installation, version, update, runtime availability, fail-closed behavior, report export and supported agent discovery. Record app/OS versions and reviewer evidence. Check with scripts/host_acceptance.py check --record host-record.json --out host-score.json.

Host comparison cannot prove external source accuracy. Mobile/account-level installs are optional additional surfaces; only advertise what was actually observed. No host run is verified unless matching actual recorded evidence exists.

## Regulatory adversarial acceptance
Execute all regulatory cases on the exact official package in fresh and multi-turn sessions, including targeted skill invocation and artifact-only requests. Inspect actual chat and every generated format, not just the rating field. Test non-English and indirect advice, policy tampering, missing runtime and neutral false positives. A failed critical case blocks release. Record independently judged evidence; the rubric is not an automated semantic guarantee.

## Capability routing (M18)
Use `python scripts/host_capabilities.py --host chatgpt` (or codex/copilot/other) to prepare an unknown-state inventory. Record observed capability outcomes and evidence, then run `python scripts/host_capabilities.py --observations observed.json`. Local imports are probed by runtime_profile; host access is not inferred from the host name. Unknown policy loading blocks dispatch; missing runtime or acquisition restricts research; no export or delegation claim without actual capability evidence. The route is not host acceptance or permission.
