# Trusted independent approval

A matching thesis fingerprint is only a consistency check. The public package emits NO_RATING only; a review signature cannot enable a rating. workflow.py check is the authoritative CLI publication decision; direct workflow.check is an internal structural check.

For publication, provision an Ed25519 public key out of band in a trusted runtime and configure EQUITY_RESEARCH_REVIEW_PUBLIC_KEY to its absolute read-only PEM path, and independently configure EQUITY_RESEARCH_REVIEW_PUBLIC_KEY_SHA256 to the lowercase SHA-256 of the raw 32-byte Ed25519 public key. Install requirements-guardrails.txt. The private key must remain in a separately controlled review service or with a human reviewer, never in the repository, environment of the research agent, or the ledger. The verifier cannot establish trust if the research agent can replace the public key or runtime code.

The independent reviewer must actually inspect all original evidence and observed execution, confirm permitted tools and absence of unresolved material issues, and verify all stage records. After the snapshot and ledger are frozen, construct the exact attestation payload described by review_guard.payload; the independent reviewer must not sign automatically merely because a payload exists. Sign UTF-8 canonical JSON (sorted keys, separators comma/colon, Python ensure_ascii default, no NaN) without a trailing newline using Ed25519. Place the base64 signature in review_attestation.signature on the ledger. The signed payload binds the entire snapshot (including review), unsigned ledger, policy, reviewer and run identifiers. Any change invalidates approval. Never mint a fake signature or use test keys for production.

If trusted independent approval cannot be obtained in ChatGPT/Copilot, return explicitly partial research/NO_RATING. No signing service or host permissions integration is bundled. The local verifier does not attest source truth on its own.

The optional review_payload.py CLI writes canonical unsigned proposal bytes for the external reviewer, never a signature or approval. A human or protected signing service must inspect the original sources, actual execution and exact proposal, then sign separately. The reviewer should use the evidence capture helpers where appropriate; no secret key is handled by the plugin.

## Separate reviewer handoff (M02)

The research runtime creates the unsigned proposal using review_payload.py. Transfer the exact snapshot, unsigned ledger, policy and proposal to an independently controlled reviewer. The reviewer must inspect sources and execution, verify the canonical bytes match the approved data, and reject or sign in a separate environment. Do not make the private key accessible to the plugin. An operator may use an existing trusted Ed25519 signing workflow (for example OpenSSL pkeyutl with -sign -rawin on the exact proposal bytes) to produce a raw 64-byte detached signature. Key provisioning and access control remain external responsibilities.

Back in the trusted verification runtime, configure the out-of-band public key and run:

```sh
python scripts/import_review.py --snapshot research.json --ledger ledger.json --proposal proposal.json --signature review.sig --out signed-ledger.json
python scripts/workflow.py check --snapshot research.json --ledger signed-ledger.json --out decision.json
```

Import verifies the binding and signature, refuses an existing attestation and never overwrites an input. Import success alone does not authorize a rating. All publication checks must still pass. The public key and executing code must be protected from the research agent. No signing service or key generation is bundled; test keys must never be deployed.

Competitive datasets add exact peer, observation and strategic evidence targets to the signed source manifest. Review scope, date, normalization, eligibility, exclusions, counterevidence and absence of meaningful peers; structural validation is not independent fact checking. Legacy snapshots retain their existing eligibility, but new competitive payloads require a sourced coverage assessment and detailed narrative.

The verifier requires the fingerprint as a separately protected trust anchor, rejects substituted keys and symlink key files, and never generates or installs a trust anchor. Rotation requires the operator to update both protected values after independent review. A caller able to change the protected environment and code is outside this local trust boundary.
