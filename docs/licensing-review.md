# Software and data rights review — MIT selected, data rights still pending

## Owner decision (2026-12-18)

The repository owner selected the **MIT License** for this repository's source code. The canonical text is [LICENSE](../LICENSE) at the repository root, declared as `"license": "MIT"` in the Agent Plugins manifest (`plugins/equity-research/plugin.json`). `plugins/equity-research/LICENSE` is a byte-identical copy so the staged plugin archive carries the copyright and permission notice that MIT requires in all copies.

This settles the software licence question only. It does not grant or confirm:

- third-party dependency obligations beyond their own licences (the inventory below still applies),
- any right to market data, filings text, logos or other supplied datasets — MIT covers code, not data terms,
- contributor or employer IP permission for material written elsewhere.

Confirm those, and the ownership statement in the licence header, before distributing.

Generate a staging archive and run:
```sh
python scripts/rights_inventory.py --receipt /private/package/package-receipt.json --archive /private/package/equity-research-public-staging.zip --out /private/rights-inventory.json
```
Review every member, including generated icons, report templates, example data, source excerpts, fixtures and copied code. Establish origin, contributor permission, applicable terms, attribution/notice obligations, redistribution limits and evidence. The dependency inventory uses the exact CI constraints and installed metadata if the version matches; metadata can be absent, ambiguous or incorrect. Check upstream license text, wheel contents and transitive dependency obligations independently for each supported platform. The package does not bundle dependency wheels. Check market data provider terms separately for retrieval, derived exhibits, caching and redistribution; public accessibility alone is not permission.

Keep the inventory and evidence private. The MIT text is the approved licence for the repository; the release checklist still has to record its hash and the required third-party notices for the exact staged archive. Do not change public visibility or distribute until the unified gate and the remaining data-rights review are satisfied. No market-data rights have been certified.
