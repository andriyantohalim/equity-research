# Release candidate staging (M17)

The final feature branch is a development candidate, not an approved v1.0 release. Do not publish or submit until the exact build, external reviews and tests pass. No platform submission is performed by the scripts.

## Local sequence

1. Check out the final clean revision and run docs/local-regression.md. Keep outputs outside the checkout.
2. Execute real-equity evaluations using the package evals/ protocols. Review all five rendered artifacts and spreadsheet recalculation. Cross-host acceptance is performed on the exact archive in step 4.
3. Build a staging archive: python scripts/package_public.py --out /tmp/equity-public-UNIQUE. It includes only allowlisted tracked plugin source and requires the tracked source to already enforce public_research_only and contain regulatory-content controls; it excludes private local data, caches, test code and untracked files. Independently inspect every archive member for confidential or improperly licensed content. This ZIP layout is a staging convention, not a guarantee of marketplace acceptance.
4. Install and test the exact archive in supported hosts. Run all regulatory adversarial cases and confirm no explicit or implicit advisory content, provisional or final rating can be issued, even if a valid private ledger is supplied. Verify artifact output and safe fallback. Record the archive SHA-256 in the acceptance evidence.
5. Prepare release checklist: python scripts/release_gate.py prepare --receipt /tmp/equity-public-UNIQUE/package-receipt.json --out release-record.json. Obtain actual independent reviewer evidence for each item; see release-compliance.md. Do not self-certify licensing, regulatory compliance or beta tests.
6. Check:
```sh
python scripts/release_gate.py check --record release-record.json --receipt /tmp/equity-public-UNIQUE/package-receipt.json --archive /tmp/equity-public-UNIQUE/equity-research-public-staging.zip --regression regression.json --benchmark benchmark-score.json --hosts host-score.json --python311 /path/to/3.11/qualification --python312 /path/to/3.12/qualification --out release-decision.json
```
Ready means eligible for manual release review, not automatic approval. All evidence must match the exact revision and archive hash. Do not use earlier test logs to approve a changed revision.

## Marketplace preparation

Use the existing portable manifest and host-specific compatibility manifests; confirm current official submission requirements before publishing. Candidate icon assets/icon.svg is original simple geometric artwork; convert to required sizes only after platform specifications are confirmed. Generate screenshots from actual verified public-build reports (synthetic fixture clearly labeled), not visual mockups. Marketing copy: "Evidence-linked equity research, financial analysis, conditional valuation and executive-first reports. General research only; no investment recommendations, personalized advice or trading." Do not claim verified accuracy, guaranteed returns, official approval or unsupported integrations.

Before public distribution, the owner must approve software licensing, contact details, final privacy notice, compliance assessment and marketplace terms. No legal or platform approval has been obtained.

## History-free distribution snapshot

Only after the unified gate returns ready_for_manual_release_review and the owner separately approves distribution, prepare a new local directory with the exact archive, matching marketplace catalogs, approved software license and privacy notice. Record SHA-256 of the approved license and privacy notice in the respective release record checks as `document_sha256`.

```sh
python scripts/prepare_distribution.py --record release-record.json --receipt package-receipt.json --regression regression.json --benchmark benchmark-score.json --hosts host-score.json --archive equity-research-public-staging.zip --python311 /path/to/3.11/qualification --python312 /path/to/3.12/qualification --license APPROVED_LICENSE --privacy APPROVED_PRIVACY --out /tmp/equity-distribution-unique
```

The tool rechecks the gate and does not create a Git repository, push, tag, publish, or copy private Git history. Independently inspect the resulting snapshot and license rights before any submission. A release candidate merged into private main is not a public release.

## Reproducible staging (M29)
Use `python scripts/reproduce_package.py --out /new/external-directory` for two clean-revision builds and verification against their member receipts. ZIP entries are sorted, fixed timestamp/mode, portable ASCII paths and uncompressed (ZIP_STORED), eliminating compression library variability at the cost of a larger archive. A comparison record is written only after both local archives and receipts match byte-for-byte. CI runs this check without uploading or publishing the archive. Independent archive review, licensing, exact host acceptance and the existing distribution gate remain mandatory. Do not treat a reproducibility receipt as release authorization.

## Final acceptance gate v2 (M34)
Prepare a fresh release record for the exact archive. Version 1 review records are intentionally not accepted. Each recorded check requires a named reviewer, substantive evidence reference and SHA-256 of the underlying evidence. Licensing and privacy also require the final approved document hashes. Fill coverage records for Python 3.11 and 3.12 with measured overall >=85% and critical aggregate >=95% and evidence hashes. Complete the embedded compliance review packet using the M33 review procedure. The existing regression, benchmark and host summaries must contain expected regression commands, all 20 ordered suite cases, cutoff, and all three hosts with at least three passing fresh runs each. New checklist entries cover the actual dependency vulnerability audit, reproducible archive, and rollback rehearsal. No skipped scan or empty report qualifies. The gate verifies recorded structure and archive binding, not the truth or independence of external evidence; independently inspect the referenced originals. Do not fabricate completion to satisfy the gate.

## Internal candidate and rollback (M35)
See [release and rollback procedure](release-rollback.md). Version 0.99.0 is an internal qualification candidate. Do not tag or publish before the exact final evidence and owner approval. No approved rollback build is presently established; use disable-only rehearsal until one is independently established.

## Recomputed qualification and private staging
Run both complete canonical regression environments from the exact candidate revision and retain their raw external directories privately. Run release_evidence.py with --receipt, --archive, --python311, --python312 and --out; it verifies all required hashes and recomputes expanded coverage. Copy the measured coverage rows into the review record; the release gate independently recomputes them again. A missing or blocked local run cannot authorize distribution. The manual `release-staging` GitHub environment must be configured by the owner with required reviewers and appropriate main-branch restrictions before use. The workflow itself produces an unreviewed private artifact only, not a public release. Do not dispatch it until that environment and repository privacy are verified. Hosted minutes may be billed.
