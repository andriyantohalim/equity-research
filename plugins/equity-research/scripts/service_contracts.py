"""Versioned, strict JSON contracts, independent of optional transport SDK."""
import json,re,uuid
from dataclasses import dataclass
from typing import Any,Literal

VERSION=1
MAX_INPUT=2_000_000
MAX_SESSIONS=16
MAX_ARTIFACT=20_000_000
FORMATS=("pdf","docx","xlsx","pptx","html","markdown")
COMMANDS=("fundamentals","technical","valuation","valuation-metrics","dividends","competitive","financial-health","advanced-analysis")

def bounded(value:Any)->Any:
    raw=json.dumps(value,allow_nan=False,ensure_ascii=False,separators=(",",":")).encode()
    if len(raw)>MAX_INPUT:raise ValueError("Request exceeds bounds")
    return json.loads(raw)

def session_id(value:str)->str:
    if not isinstance(value,str) or not re.fullmatch(r"[0-9a-f]{32}",value):
        raise ValueError("Opaque session ID required")
    return value

def new_id()->str:return uuid.uuid4().hex

def exact(data,fields):
    if not isinstance(data,dict) or set(data)!=set(fields):raise ValueError("Unexpected request fields")
    return bounded(data)

@dataclass(frozen=True)
class AnalysisRequest:
    session:str
    commands:tuple[str,...]
    @classmethod
    def parse(cls,data):
        row=exact(data,("session","commands"));commands=row["commands"]
        if not isinstance(commands,list) or not commands or any(not isinstance(k,str) or k not in COMMANDS for k in commands) or len(set(commands))!=len(commands):
            raise ValueError("Explicit supported command list required")
        return cls(session_id(row["session"]),tuple(commands))

@dataclass(frozen=True)
class ReportRequest:
    session:str
    format:str
    features:tuple[str,...]
    @classmethod
    def parse(cls,data):
        from capability_gate import STANDARD
        row=exact(data,("session","format","features"));features=row["features"]
        if row["format"] not in FORMATS or not isinstance(features,list) or not features or any(not isinstance(k,str) or k not in STANDARD for k in features) or len(set(features))!=len(features):
            raise ValueError("Only standard research scope is available over this transport")
        return cls(session_id(row["session"]),row["format"],tuple(features))

def response(status:Literal["ready","blocked","candidate","completed","hashes_match"],**fields)->dict:
    if status not in ("ready","blocked","candidate","completed","hashes_match"):raise ValueError("Unknown response status")
    if set(fields)&{"version","status","rating","host_acceptance"}:raise ValueError("Reserved response fields")
    return {"version":VERSION,"status":status,"rating":"NO_RATING","host_acceptance":"not_established",**fields}
