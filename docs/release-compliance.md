# Release compliance and privacy assessment (not a legal certification)

All official direct installs and archives are public research-only. Both provisional and final ratings are unavailable in the shipped runtime, even with a modified configuration or signed review. The legacy rating implementation is retained in private Git history and an internal archival branch only; do not expose that history or branch inadvertently. Local pattern checks and skill instructions are not a host security sandbox; the exact build must pass independent semantic and cross-host review.

## Required external decisions before distribution
- Obtain independent qualified legal assessment under Singapore's Financial Advisers Act and target-market laws of general research, conditional valuations and reports, not just ratings. Do not assume a free product or disclaimer is exempt. Document scope, permitted markets and reviewer approval.
- Review current marketplace policies, terms, developer identity and submission rules on official platform sites.
- Confirm rights to every source, chart, dataset, logo, dependency and distributed artifact. The repository source code is MIT licensed (`LICENSE`); confirm third-party dependency and data terms for each distributed artifact before publication. MIT covers code, not market data.
- Map data flows and retention, review any host provider's privacy terms and prepare an accurate public privacy notice. This package itself does not bundle a hosted database or telemetry; it can read user-supplied files, cache public SEC responses and write local outputs. Hosts and external services may process prompts and files under their own terms. Avoid personal holdings, credentials, licensed exports or production signing keys in reports, logs and release archives. Do not promise host deletion or retention settings.
- Validate tool permissions, untrusted source handling, local cache cleanup, key isolation and incident-reporting process. Test all supported desktop hosts and public research-only build.
- Obtain independent beta feedback and resolve critical issues. Use a monitored release contact and rollback plan.

The repository remains private; no public submission, legal approval, data-rights review or verified privacy-policy publication has been completed. The software licence is MIT; that decision is not a legal or marketplace approval. Release evidence must be recorded by actual reviewers, not inferred from this checklist.

## Private repository hygiene
Run `python scripts/audit_repository.py --out /tmp/equity-hygiene-unique.json` from a trusted checkout after refreshing remote references. Review active PRs separately and investigate every unmerged or occupied branch. The inventory never removes anything, does not scan historical secrets, and does not certify licensing. Do not delete branches or worktrees, rewrite history, grant a license, create public tags, or publish without owner approval. Prefer a clean, separately reviewed distribution snapshot rather than exposing private development history. Tag only the exact approved revision with an annotated release tag after qualification; the manifest version is not a release approval.

See [software and data rights review](licensing-review.md) for the inventory and owner decision procedure. The owner selected the MIT License for the repository source; third-party dependency and data rights review is still outstanding.

See [draft privacy notice](privacy-draft.md) and [data flow inventory](privacy-data-flows.json). The owner must resolve open privacy decisions before approving a final notice; do not use the draft as public terms.

See [regulatory and marketplace review packet](marketplace-review.md) for dated official references and a revision-bound external review template. No legal or platform conclusion has been recorded.
