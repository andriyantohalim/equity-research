"""Opt-in local research diagnostics. Never acquire market data, rerun research or upload."""
import argparse
import json
import sys
from pathlib import Path
from debug_config import configure,validate
from installation_diagnostics import diagnose
from security_guard import read_json
from runtime_profile import ROOT
from regulatory_guard import require_policy
from debug_trace import normalize,summarize
from debug_checks import timed,binding
from debug_scorecard import score
from debug_review import inspect
from debug_defects import classify
from debug_archive import export as export_archive,verify as verify_archive
from debug_feedback import drafts
from debug_cross_host import assess as compare_hosts
from zipfile import BadZipFile

def collect(config,events=None,*,source=None,directory=None,request=None,pending=None,reply=None,evidence=None):
    config=validate(config)
    policy,_=timed('policy',require_policy)
    if policy['status']!='pass':raise ValueError('Diagnostic policy unavailable')
    install,result=timed('installation',diagnose,lambda v:{'local_checks_pass':'pass','limited':'partial','blocked':'blocked'}[v['status']])
    if result is None:raise ValueError('Installation diagnostics unavailable')
    checks=[policy,install,*binding(config,source,directory,request,pending,reply,evidence)]
    review_codes=[]
    if config["mode"] in ("feedback","both"):
        review,review_codes=inspect(config,source,directory,request,pending,reply,evidence,next((r["status"] for r in checks if r["check"]=="report_binding"),None))
        checks.extend(review)
    trace=normalize([] if events is None else events)
    return {"version":1,"config":config,"environment":{"plugin_version":result["package_version"],
             "python":result["python"],"runtime_profile":result["runtime_profile"],
             "installation_status":result["status"],"supported_python":result["runtime_profile"] in ("full","dev")},
             "host_acceptance":"not_established","rating":"NO_RATING",
             "trace":trace,"host_stages":summarize(trace),"local_checks":checks,"review_codes":review_codes,"defects":classify(config,checks,summarize(trace),review_codes),"scorecard":score(config,checks) if config["mode"] in ("feedback","both") else None}

def write_new(target,value):
    target=Path(target).resolve()
    if target==ROOT or ROOT in target.parents:raise ValueError("External output required")
    with target.open("x",encoding="utf-8") as f:json.dump(value,f,indent=2,allow_nan=False)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="action",required=True)
    c=sub.add_parser("configure")
    c.add_argument("--mode",required=True,choices=("debug","feedback","both"))
    c.add_argument("--host",required=True);c.add_argument("--scope",required=True)
    c.add_argument("--command",action="append",default=[]);c.add_argument("--format")
    c.add_argument("--out",required=True)
    d=sub.add_parser("collect")
    d.add_argument("--trace");
    for k in ("input","directory","configuration","pending","reply","evidence"):d.add_argument("--"+k)
    d.add_argument("--config",required=True);d.add_argument("--out",required=True)
    z=sub.add_parser('archive');z.add_argument('--record',required=True);z.add_argument('--out',required=True)
    v=sub.add_parser('verify-archive');v.add_argument('--archive',required=True)
    f=sub.add_parser('draft-issues');f.add_argument('--record',required=True);f.add_argument('--out',required=True)
    h=sub.add_parser('compare-hosts');h.add_argument('--archive',action='append',required=True);h.add_argument('--out',required=True)
    a=p.parse_args()
    try:
        require_policy()
        if a.action=='compare-hosts':
            write_new(a.out,compare_hosts(a.archive));return 0
        if a.action=='draft-issues':
            write_new(a.out,drafts(read_json(a.record)));return 0
        if a.action=='archive':
            export_archive(read_json(a.record),a.out);return 0
        if a.action=='verify-archive':
            print(json.dumps(verify_archive(a.archive),indent=2));return 0
        result=configure(a.mode,a.host,a.scope,a.command,a.format) if a.action=="configure" else collect(read_json(a.config),read_json(a.trace) if a.trace else None,source=a.input,directory=a.directory,request=read_json(a.configuration) if a.configuration else None,pending=read_json(a.pending) if a.pending else None,reply=read_json(a.reply) if a.reply else None,evidence=read_json(a.evidence) if a.evidence else None)
        write_new(a.out,result)
        return 0
    except (ValueError,KeyError,TypeError,OSError,AttributeError,ImportError,BadZipFile):
        print("Diagnostic input or output blocked",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
