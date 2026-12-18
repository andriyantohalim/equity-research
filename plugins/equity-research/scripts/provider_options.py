"""Source suggestions are capability categories, not installation or authorization."""
from provider_discovery import discover

CATEGORIES={"prices":"Historical OHLCV and corporate-action metadata provider",
            "financials":"Global financial statements and regulatory filing provider",
            "identity":"Security identity and exchange reference-data provider",
            "consensus":"Authorized financial-estimates provider",
            "macro":"Official economic series provider",
            "industry":"Industry statistics and research provider",
            "competitive":"Comparable company financial-data provider",
            "valuation":"Capital structure and dated market-data provider"}
def options(datasets,inventory,*,discovery_status,public_only=False,allowed_ids=None):
    if type(public_only) is not bool:
        raise ValueError("Explicit boolean preference required")
    result=discover(datasets,inventory,discovery_status=discovery_status,allowed_ids=allowed_ids)
    # Do not infer that a primary or secondary source is public: the host must
    # supply a scoped allowlist for public-source-only requests.
    if public_only and allowed_ids is None:
        raise ValueError("Public-source-only requires an explicit permitted source list")
    for dataset,row in result["datasets"].items():
        row["selection"]=row["candidate_ids"][0] if row["candidate_ids"] else None
        row["suggestion"]=None if row["selection"] else CATEGORIES.get(dataset,"Specialized authorized "+dataset+" research source")
        row["action"]="use_visible_candidate" if row["selection"] else "notify_optional_source_or_continue"
    result["public_only"]=public_only
    result["authorization"]="host_permissions_required"
    return result
