"""Supplied evidence only; never interpret caller metadata as provider authorization."""
import json
from research import validate
from security_guard import scan
from output_guard import ensure_safe_output
from guardrail_engine import digest
from provider_adapters import Binding,acquire
from service_contracts import bounded

def checked_snapshot(snapshot):
    snapshot=bounded(snapshot)
    if validate(snapshot)["errors"] or scan(snapshot):raise ValueError("Invalid or unsafe evidence")
    ensure_safe_output(snapshot,None)
    return snapshot

def combine(seed,packets):
    if not isinstance(packets,dict) or not packets or not set(packets)<={"financials","prices"}:
        raise ValueError("Only explicit supplied financials/prices packets supported")
    seed=checked_snapshot(seed)
    packets=bounded(packets)
    inventory=[];bindings=[]
    for dataset,packet in sorted(packets.items()):
        packet=checked_snapshot(packet)
        provider="supplied_"+dataset
        inventory.append({"id":provider,"kind":"user_supplied","datasets":[dataset],"authorized":True,
                          "read_only":True,"instrument_only":True,"contract_verified":True})
        bindings.append(Binding(provider,dataset,lambda value=packet:value))
    result,receipt=acquire(seed,inventory,bindings,datasets=list(sorted(packets)))
    result=checked_snapshot(result)
    return result,{"origin":"caller_supplied_packets","snapshot_sha256":digest(result),
                   "packet_sha256":{k:digest(v) for k,v in packets.items()},
                   "acquisition":receipt,"source_authenticity":"not_established","live_provider_access":False}

def ingest(row,snapshot,provenance=None):
    if row["state"]!="empty":raise ValueError("Snapshot immutable; create a new session for changes")
    value=checked_snapshot(snapshot)
    record=provenance or {"origin":"caller_supplied_snapshot","snapshot_sha256":digest(value),
                         "source_authenticity":"not_established","live_provider_access":False}
    if record["snapshot_sha256"]!=digest(value):raise ValueError("Evidence binding mismatch")
    with (row["folder"]/"snapshot.json").open("x",encoding="utf-8") as stream:
        json.dump(value,stream,allow_nan=False,ensure_ascii=False,separators=(",",":"))
    row.update(state="validated",snapshot_sha256=digest(value),provenance=record)
    return record
