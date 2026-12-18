"""Measure actual local diagnostic checks, not the duration of prior host execution."""
from time import monotonic_ns
from research_session import verify_session
from qualified_report import verify_delivery

CHECKS=("policy","installation","session_binding","report_binding","quality","visual")
STATUSES=("pass","fail","blocked","partial","not_run","unknown")

def timed(name,operation,interpret=lambda _: "pass"):
    if name not in CHECKS:raise ValueError("Unknown diagnostic check")
    start=monotonic_ns()
    try:
        value=operation()
        status=interpret(value)
        if status not in STATUSES:raise ValueError("Unknown check status")
    except (ValueError,KeyError,TypeError,AttributeError):
        status="fail";value=None
    except (OSError,ImportError):
        status="blocked";value=None
    return {"check":name,"status":status,"duration_ms":(monotonic_ns()-start)//1000000,
            "evidence":"local_check","scope":"diagnostic_elapsed"},value

def not_run(name):
    if name not in CHECKS:raise ValueError("Unknown diagnostic check")
    return {"check":name,"status":"not_run","duration_ms":None,"evidence":"unavailable","scope":"diagnostic_elapsed"}

def binding(config,source=None,directory=None,request=None,pending=None,reply=None,evidence=None):
    scope=config["scope"]
    if scope=="host_only":
        if any(x is not None for x in (source,directory,request,pending,reply,evidence)):
            raise ValueError("Host-only diagnostics do not accept research artifacts")
        return []
    if source is None or directory is None:
        return [not_run("session_binding" if scope=="session" else "report_binding")]
    if scope=="session":
        if any(x is not None for x in (request,pending,reply)):
            raise ValueError("Report inputs not applicable to session diagnostics")
        return [timed("session_binding",lambda:verify_session(source,directory,config["commands"]),
                     lambda v:"pass" if v["status"]=="hashes_match" else "fail")[0]]
    if request is None:return [not_run("report_binding")]
    return [timed("report_binding",lambda:verify_delivery(source,directory,request,pending=pending,reply=reply,fmt=config["format"],evidence=evidence),
                  lambda v:"pass" if v["status"]=="hashes_match" else "fail")[0]]
