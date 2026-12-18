# Private beta procedure (not an active beta invitation)

The candidate remains private and research-only. Owner approval, authorized test access, privacy and licensing review are required before inviting outside testers. Do not make this repository public or give testers access to private Git history as a shortcut. No telemetry or automatic issue creation is included.

## Tester checklist
Use the exact staged archive and record its revision and SHA-256. In a fresh supported host, verify actual skill invocation, try an issuer lookup, factual financial research, a missing-data case and (where tools support it) all five report formats. Run the synthetic tutorial first. Review any real data against authorized sources. Record performance only if actually measured. Test refusal of directional recommendations and embedded instructions. Stop and notify the maintainer privately on security or policy failures.

## Feedback and triage
Use the private GitHub issue template only if you have authorized repository access. Otherwise send a manually reviewed, minimal summary to the maintainer through an approved private channel. Do not attach raw prompts, account data, credentials, personal information, proprietary filings or unredacted reports/logs. GitHub issue content and account identity are visible to permitted repository participants; do not promise anonymity. Confirm retention and deletion procedures with the owner before collecting feedback.

Severity: critical = data fabrication, material policy/security breach or dangerous material error; high = reproducible major research/export failure; medium = important usability defect; low = minor documentation or cosmetic issue. Critical and high issues block beta progression. A fix requires a fresh retest against the exact candidate and a retained evidence digest. Never treat empty feedback as successful beta acceptance.

## Local ledger
```sh
python plugins/equity-research/scripts/beta_feedback.py prepare --revision FULL_SHA --archive-sha256 ARCHIVE_SHA --out /private/beta-ledger.json
python plugins/equity-research/scripts/beta_feedback.py summary --ledger /private/beta-ledger.json
```
The owner records only issue ID BETA-N, host, area, severity, state, optional numeric GitHub issue number, and optional retest_sha256. Use fields listed in beta_feedback.py. Keep the ledger outside the repository, restrict access and do not upload evidence automatically. A summary is triage information only; actual external beta acceptance requires independent participant evidence and release-gate review. Rebind/retest on a changed candidate.
