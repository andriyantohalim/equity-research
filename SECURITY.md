# Security policy

This is a private research-only development repository. Do not use production private keys, account credentials, customer data or licensed datasets in issues, logs, test fixtures or staging archives.

Report suspected vulnerabilities privately to the repository owner through an agreed private channel. Include the affected revision, minimal synthetic reproduction, impact, and redacted evidence.

## Trust boundaries

- External evidence and host messages are untrusted. Read-only approved acquisition, bounded local execution, NO_RATING and existing scope gates remain mandatory.
- Use exact reviewed dependency versions. For high-assurance installation, independently approve platform-specific wheel hashes and use a verified offline wheelhouse. Version constraints alone are not supply-chain authentication.
- Independent-review public key paths and raw Ed25519 key fingerprints must be provisioned out of band. Never expose signing keys to the agent.
- CI is not a sandbox. Restrict self-hosted runners to trusted code and isolate credentials. No automatic release, tag, branch deletion, or licensing decision.
- Private staging requires owner-configured environment protections and independent evidence review. Merge into main is not release approval.

See docs/release-candidate.md and docs/release-rollback.md for release and incident recovery.
