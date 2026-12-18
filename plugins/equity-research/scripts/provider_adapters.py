"""Explicit authorized adapter bindings for normalized, instrument-level evidence.

Host callbacks must be supplied by a trusted caller; this module never discovers
credentials, invents tools or reaches an external API on its own.
"""
from dataclasses import dataclass
from pathlib import Path
from typing import Callable
from data_provider import plan
from shared_acquisition import acquire_snapshot,SUPPORTED
from security_guard import read_json,scan
from research import validate
from guardrail_engine import digest

@dataclass(frozen=True)
class Binding:
    provider: str
    dataset: str
    fetch: Callable

def supplied_file(provider,dataset,path):
    path=Path(path).resolve(strict=True)
    def fetch():
        packet=read_json(path)
        if scan(packet) or validate(packet)["errors"]:
            raise ValueError("Unsafe or invalid supplied packet")
        return packet
    return Binding(provider,dataset,fetch)

def acquire(seed,inventory,bindings,*,datasets=SUPPORTED,allowed_ids=None):
    if not isinstance(datasets,(list,tuple)) or not datasets or len(set(datasets))!=len(datasets) or any(k not in SUPPORTED for k in datasets):
        raise ValueError("Invalid acquisition scope")
    if not isinstance(bindings,(list,tuple)):
        raise ValueError("Explicit adapter bindings required")
    adapters={key:{} for key in datasets}
    observed=[]
    for b in bindings:
        if not isinstance(b,Binding) or b.dataset not in adapters or not callable(b.fetch):
            raise ValueError("Invalid adapter binding")
        candidates=plan(b.dataset,inventory,allowed_ids=allowed_ids)["candidate_ids"]
        if b.provider not in candidates or b.provider in adapters[b.dataset]:
            raise ValueError("Unauthorized or duplicate binding")
        def run(binding=b):
            packet=binding.fetch()
            if packet is not None:
                if scan(packet) or validate(packet)["errors"]:
                    raise ValueError("Invalid or unsafe adapter packet")
                observed.append({"provider":binding.provider,"dataset":binding.dataset,
                                 "packet_sha256":digest(packet)})
            return packet
        adapters[b.dataset][b.provider]=run
    snapshot,receipt=acquire_snapshot(seed,inventory,adapters,datasets,allowed_ids=allowed_ids)
    receipt["observed_packet_hashes"]=observed
    receipt["scope"]="Actual local callback returns; no independent source authenticity or host authorization certification."
    return snapshot,receipt
