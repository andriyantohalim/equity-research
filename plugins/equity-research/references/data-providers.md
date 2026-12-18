# Data providers v1

## Scope

SEC public EDGAR listing map and company facts, conservative annual and directly reported standalone-quarter US-GAAP USD normalization, plus user-authorized daily OHLCV CSV. No market-data subscription, no API key, no scraping and no trading. SEC data is public but must follow fair-access policy. The listing map is current, not a historical security master; confirm identity, share class, currency and original filings before research. Live provider results have not been independently verified by the implementation tests.

From package root:
```sh
export SEC_USER_AGENT="Your organization your-real-contact-email"
python3 scripts/providers.py --ticker NVDA --as-of YYYY-MM-DD --out output/research.json
# Optional authorized market export; substitute actual retrieval timestamp and source URL.
python3 scripts/providers.py --ticker NVDA --as-of YYYY-MM-DD \
  --prices-csv /path/to/prices.csv --price-basis raw \
  --price-source https://provider.example/data --price-retrieved-at YYYY-MM-DDTHH:MM:SS+00:00 \
  --out output/research.json
python3 scripts/research.py validate --input output/research.json --out output/validation.json
```

CSV columns: date,open,high,low,close,volume; optional ticker,currency. Daily regular-session prices and consistent adjustment basis must be confirmed by the operator. Source URL must be credential-free; retrieval timestamp is the actual download date. Never substitute an example URL or date for real provenance. The importer filters post-as-of bars, rejects duplicate or invalid rows, and does not claim the last bar is the latest trading session. No automatic price feed is bundled: use data you are authorized to export.

SEC responses are cached under output/provider-cache (24-hour TTL); --offline only uses cached files, never accesses the network. Keep aggregate SEC requests below official limits across machines. Raw responses remain separate from normalized rows. SEC company facts can include restated comparatives: each annual period selects one eligible filing accession, records availability date and accession, and never mixes accessions. Later amendments with no annual-duration facts are not automatically reconciled; review original filings. Conflicting values remain null. Mapping excludes custom taxonomy tags, debt aggregation, quarterly/YTD derivation, IFRS, sector-specific metrics and valuation assumptions. Balance mismatches are flagged and equity withheld. Weighted-average diluted shares are not necessarily current valuation shares.

A normalized snapshot is partial; the validator checks structure, not factual accuracy. Inspect provider_metadata and adjacent validation JSON. No forecast, thesis review, valuation or rating is generated. If sources are missing, do not invent data. No permission to redistribute licensed CSV data is implied.

Official references:
- https://www.sec.gov/search-filings/edgar-application-programming-interfaces
- https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data

## Optional host/MCP selection

The equity-data-provider skill uses independently available host tools when cross-plugin calls are supported. No vendor SDK, endpoint, installation, account access or MCP server is bundled. IBKR is an illustrative optional provider, not a tested integration. Inspect actual contracts and independently authorized permissions. Never request private account data or execute orders. Prefer primary evidence for financials, macro and issuer events; structured exchange/licensed data for daily OHLCV; original releases for news. Fall back to independently permitted public sources. Reject look-ahead and unverified adjustment/session basis; never label delayed or unknown quotes real-time.

The optional Python planner takes a trusted host/operator inventory, not raw tool output. Each descriptor has exactly id (non-secret local capability ID), kind (primary, structured, user_supplied, secondary, cache), datasets (identity, prices, financials, macro, news, events, dividends), authorized, read_only, instrument_only and contract_verified (all booleans independently verified by the host/operator). Do not put credentials or personal information in the inventory. Synthetic example:
```json
[{"id":"example-market-data","kind":"structured","datasets":["prices"],"authorized":true,"read_only":true,"instrument_only":true,"contract_verified":true}]
```
```sh
python3 scripts/data_provider.py --dataset prices --inventory inventory.json
```
The result is a ranked candidate list, not a tool call, evidence receipt or permission grant. Use --allow ID repeatedly to narrow the plan. The host invokes actual exposed tools, checks licensing and validates output using existing contracts. For local callable providers reuse acquisition_fallback.acquire; do not convert integrity errors into ordinary missing data. Record actual attempts and evidence in the existing canonical schema. Test real cross-host behavior separately.

The interim importer accepts only directly reported 75-105-day duration facts from 10-Q/10-Q/A filings. Six/nine-month YTD flows are excluded from quarter metrics, and Q4 is never inferred. It retains accession provenance and supports additional exact GAAP accounting tags. Missing components remain null; separate depreciation is not replaced by combined D&A.
