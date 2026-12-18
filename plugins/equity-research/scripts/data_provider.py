"""Pure planning for host-exposed research tools, not discovery or execution.

Inventory must come from trusted host metadata and authorization, not retrieved
content. This does not grant permissions or validate financial observations.
"""
import argparse
import json
from pathlib import Path

PREFERENCES = {
    "identity": ("primary", "structured", "user_supplied", "secondary", "cache"),
    "prices": ("structured", "primary", "user_supplied", "secondary", "cache"),
    "financials": ("primary", "structured", "user_supplied", "secondary", "cache"),
    "macro": ("primary", "structured", "user_supplied", "secondary", "cache"),
    "news": ("primary", "structured", "secondary", "user_supplied", "cache"),
    "events": ("primary", "structured", "secondary", "user_supplied", "cache"),
    "dividends": ("primary", "structured", "user_supplied", "secondary", "cache"),
    "business": ("primary", "structured", "user_supplied", "secondary", "cache"),
    "industry": ("primary", "structured", "secondary", "user_supplied", "cache"),
    "competitive": ("primary", "structured", "user_supplied", "secondary", "cache"),
    "consensus": ("structured", "primary", "user_supplied", "secondary", "cache"),
    "calendar": ("primary", "structured", "secondary", "user_supplied", "cache"),
    "valuation": ("primary", "structured", "user_supplied", "secondary", "cache"),
    "sentiment": ("primary", "structured", "secondary", "user_supplied", "cache"),
}
FIELDS = {"id", "kind", "datasets", "authorized", "read_only", "instrument_only", "contract_verified"}


def plan(dataset, inventory, *, allowed_ids=None):
    """Return ranked candidates only; empty allowlist permits no provider."""
    if dataset not in PREFERENCES:
        raise ValueError("Unsupported research dataset")
    if not isinstance(inventory, list):
        raise ValueError("Inventory must be a list")
    if allowed_ids is not None and (not isinstance(allowed_ids, list)
            or any(not isinstance(x, str) or not x.strip() for x in allowed_ids)):
        raise ValueError("Invalid allowed IDs")
    preferences = PREFERENCES[dataset]
    eligible, seen = [], set()
    for entry in inventory:
        if not isinstance(entry, dict) or set(entry) != FIELDS:
            raise ValueError("Invalid provider descriptor")
        ident = entry["id"]
        if not isinstance(ident, str) or not ident.strip() or len(ident) > 200 or ident in seen:
            raise ValueError("Invalid or duplicate provider ID")
        seen.add(ident)
        kind, datasets = entry["kind"], entry["datasets"]
        if not isinstance(kind, str) or kind not in preferences:
            raise ValueError("Invalid provider kind")
        if not isinstance(datasets, list) or any(not isinstance(x, str) or x not in PREFERENCES for x in datasets):
            raise ValueError("Invalid provider datasets")
        flags = ("authorized", "read_only", "instrument_only", "contract_verified")
        if any(type(entry[key]) is not bool for key in flags):
            raise ValueError("Provider permission flags must be booleans")
        if all(entry[key] for key in flags) and dataset in datasets and (allowed_ids is None or ident in allowed_ids):
            eligible.append((preferences.index(kind), ident))
    eligible.sort(key=lambda item: item[0])
    return {"dataset": dataset, "candidate_ids": [ident for _, ident in eligible],
            "scope": "plan_only", "executed": False}


def execute_local(dataset, inventory, adapters, validate_observation, *, allowed_ids=None):
    """Execute only caller-supplied, authorized read-only adapters.

    The validator must raise on identity/contract failures, not return a
    truthy/falsey approximation. No remote tool discovery or permission grant.
    Unbound candidates are not attempts. Never catch integrity failures.
    """
    from acquisition_fallback import acquire
    if not isinstance(adapters, dict) or not callable(validate_observation):
        raise ValueError("Local adapters and validation callback required")
    candidates = plan(dataset, inventory, allowed_ids=allowed_ids)["candidate_ids"]
    def checked(fetch):
        def run():
            observation = fetch()
            if observation is not None:
                validate_observation(observation)
            return observation
        return run
    calls = []
    for ident in candidates:
        if ident in adapters:
            if not callable(adapters[ident]):
                raise ValueError("Invalid adapter")
            calls.append((ident, checked(adapters[ident])))
    return acquire(calls)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", required=True, choices=tuple(PREFERENCES))
    parser.add_argument("--inventory", required=True, type=Path)
    parser.add_argument("--allow", action="append", default=None)
    args = parser.parse_args(argv)
    try:
        with args.inventory.open(encoding="utf-8") as stream:
            result = plan(args.dataset, json.load(stream), allowed_ids=args.allow)
    except (ValueError, OSError):
        parser.error("Invalid provider inventory or source constraints")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
