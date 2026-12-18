"""Ingest normalized host evidence through the existing canonical acquisition validator."""
from copy import deepcopy
from data_provider import plan
from shared_acquisition import acquire_snapshot, SUPPORTED
from guardrail_engine import digest

def ingest(seed,inventory,packets,*,allowed_ids=None):
    if not isinstance(packets,list) or not packets:
        raise ValueError("Observed normalized packets required")
    adapters={}
    receipts=[]
    for row in packets:
        if set(row)!={"dataset","provider","packet","packet_sha256"}:
            raise ValueError("Unexpected packet envelope")
        dataset,provider=row["dataset"],row["provider"]
        if dataset not in SUPPORTED or dataset in adapters:
            raise ValueError("One selected packet per supported dataset")
        if provider not in plan(dataset,inventory,allowed_ids=allowed_ids)["candidate_ids"]:
            raise ValueError("Provider not eligible")
        packet=deepcopy(row["packet"])
        if digest(packet)!=row["packet_sha256"]:
            raise ValueError("Packet digest mismatch")
        adapters[dataset]={provider:lambda packet=packet:packet}
        receipts.append({"dataset":dataset,"provider":provider,"packet_sha256":row["packet_sha256"]})
    out,receipt=acquire_snapshot(seed,inventory,adapters,list(adapters),allowed_ids=allowed_ids)
    receipt["host_packets"]=receipts
    receipt["scope"]="Normalized caller-captured host packets; no original source authenticity or invocation certification."
    return out,receipt
