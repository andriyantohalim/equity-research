# Regulatory and marketplace review packet — unapproved

Reference links checked on 2026-12-12. Recheck official rules and effective dates on the actual submission date. These links are starting points, not a legal opinion or a certification of the product.

- [Singapore Financial Advisers Act 2001](https://sso.agc.gov.sg/Act/FAA2001?WholeDoc=1): qualified counsel should assess the Second Schedule's treatment of investment research reports, licensing/exemptions, commercial model, disclosures and distribution scope. Research-only policy and disclaimers do not by themselves establish exemption.
- [Singapore Personal Data Protection Act](https://sso.agc.gov.sg/Act/PDPA2012): review applicable privacy obligations, retention, transfers, protection, individual requests and incident response.
- [MAS](https://www.mas.gov.sg/): assess current applicable instruments and requirements and identify local legal review for each intended market. Do not assume international availability establishes permission.
- [OpenAI plugin packaging](https://developers.openai.com/plugins/build/plugins) and [submission](https://developers.openai.com/plugins/deploy/submission): check current package layout, manifest, eligible distribution route, policies, developer verification, icons, privacy/support links, and required review. Private installability is not public listing approval.
- [GitHub Copilot plugin reference](https://docs.github.com/en/copilot/reference/plugin-and-marketplace-reference): verify actual host catalog compatibility, distribution permissions and supported features; a custom catalog is not approval for a public listing.

Prepare an exact-build review:
```sh
python scripts/compliance_review.py --revision FULL_SHA --archive-sha256 ARCHIVE_SHA --out /private/compliance-review.json
```
Record permitted target markets, actual reviewer, date, scope and evidence digest for every check. Use the same command with --record and a new output to check completeness. Keep substantive opinions and source captures privately. Qualified independent human review and owner approval are mandatory; no script submits a plugin or grants legal clearance. If any reviewer rejects or restricts the product, stop affected distribution and revise before retesting. Never override research-only policy.
