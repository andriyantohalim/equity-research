"""Local canonical acquisition for financials/prices; caller binds authorized adapters."""
from copy import deepcopy
from research import validate
from security_guard import scan
from guardrail_engine import digest
from data_provider import execute_local

SUPPORTED=("financials","prices")
IDENTITY=("issuer","ticker","exchange","currency")

def acquire_snapshot(seed,inventory,adapters,datasets=SUPPORTED,*,allowed_ids=None):
    if validate(seed)["errors"] or scan(seed):raise ValueError("Invalid seed")
    if not isinstance(datasets,(tuple,list)) or not datasets or any(k not in SUPPORTED for k in datasets):raise ValueError("Unsupported acquisition scope")
    if any(seed[k] for k in datasets) or seed.get("data_availability"):raise ValueError("Use an empty seed for requested datasets")
    out=deepcopy(seed);sources={s["id"]:s for s in out["sources"]};attempts={}
    for key in dict.fromkeys(datasets):
        def checked(packet):
            if validate(packet)["errors"] or scan(packet):raise ValueError("Invalid or unsafe provider packet")
            if (any(packet["security"][k]!=out["security"][k] for k in IDENTITY)
                or packet["as_of"]!=out["as_of"] or packet.get("synthetic",False)!=out.get("synthetic",False)
                or packet["price_basis"]!=out["price_basis"]):
                raise ValueError("Provider identity, cutoff or price basis mismatch")
            if not packet[key]:
                from acquisition_fallback import ProviderUnavailable
                raise ProviderUnavailable("missing","No canonical rows")
            for s in packet["sources"]:
                if s["id"] in sources and s!=sources[s["id"]]:raise ValueError("Conflicting source ID")
        packet,state=execute_local(key,inventory,adapters.get(key,{}),checked,allowed_ids=allowed_ids)
        attempts[key]=state
        if packet is not None:
            out[key]=deepcopy(packet[key])
            for s in packet["sources"]:sources[s["id"]]=deepcopy(s)
    out["sources"]=list(sources.values())
    if validate(out)["errors"]:raise ValueError("Combined snapshot invalid")
    return out,{"status":"structural_pass","snapshot_sha256":digest(out),"datasets":attempts,
                "verification":"not_independently_verified","scope":"Local adapter observations; no live host discovery or source certification."}
