# Release candidate and rollback procedure

Candidate 0.99.0 is an internal development candidate, not v1.0, not an approved release and not an announcement. The numeric version preserves current manifest validation. No public tag or GitHub release is created here.

## Go/no-go
Use the exact clean main revision after CI succeeds, regenerate the staging archive, and retain the package receipt and reproduction evidence outside the checkout. Run the final v2 release gate using actual external evidence. The owner and qualified reviewers must separately approve the final license, privacy notice, allowed markets, security review and distribution route. Review the exact archive, legal review, host acceptance, real-company benchmark, beta results, coverage and rollback rehearsal. If blocked, keep the package private. Even a gate pass means eligible for manual review only. Do not publish private Git history.

## Rollback rehearsal
Run `python scripts/rollback_plan.py --receipt /private/package/package-receipt.json --archive /private/package/equity-research-public-staging.zip --out /private/rollback-plan.json`. If there is no previously approved public release (current project state), rehearse disabling the affected installs and staying disabled; never downgrade to a merely green development candidate. To consider a prior approved package supply all three --previous-receipt, --previous-archive and --previous-approval. The prior owner approval record must contain revision, archive_sha256, status owner_approved_distribution, decision_sha256 and owner. Independently verify the underlying decision, not just its recorded digest, and recheck that the prior version is safe to restore.

Rehearse on authorized nonproduction hosts. Record observed disable/reinstall or disable-only steps, fresh smoke test, policy preflight, affected regression, actual outcome, reviewer and exact artifact hashes. Keep evidence private. Do not mark rollback_rehearsal pass from a generated plan alone.

## Incident procedure
Stop affected distribution; preserve minimal evidence and contain access; route security or privacy incidents through the owner-approved private contact and review any legal notification duties. Do not publish raw reports, prompts or logs. Identify the affected exact revision, isolate the cause, fix on a new branch, test and review. Restore only after owner and independent review. If no approved safe build exists, remain disabled. Avoid rewriting shared main or deleting private history; use reviewed corrective PRs. Actual marketplace disable/update controls are host-dependent and must be tested by the owner.
