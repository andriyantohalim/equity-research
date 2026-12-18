"""Strict opt-in local diagnostic configuration; no credentials or free-text fields."""
from host_capabilities import HOSTS
from research_session import COMMANDS
from scoped_export import SUFFIX

def configure(mode,host,scope,commands=(),fmt=None):
    if mode not in ("debug","feedback","both") or host not in HOSTS or scope not in ("host_only","session","report"):
        raise ValueError("Unsupported diagnostic configuration")
    if not isinstance(commands,(list,tuple)) or any(c not in COMMANDS for c in commands) or len(set(commands))!=len(commands):
        raise ValueError("Invalid command scope")
    if scope=="session" and not commands or scope!="session" and commands:
        raise ValueError("Commands required only for session scope")
    if (scope=="report" and fmt not in SUFFIX) or (scope!="report" and fmt is not None):
        raise ValueError("Report format must match scope")
    return {"version":1,"mode":mode,"host":host,"scope":scope,"commands":list(commands),"format":fmt}

def validate(config):
    if not isinstance(config,dict) or set(config)!={"version","mode","host","scope","commands","format"} or type(config["version"]) is not int:
        raise ValueError("Exact diagnostic config required")
    expected=configure(config["mode"],config["host"],config["scope"],config["commands"],config["format"])
    if config!=expected:raise ValueError("Invalid diagnostic configuration")
    return expected
