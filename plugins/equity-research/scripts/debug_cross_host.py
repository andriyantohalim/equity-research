"""Compare verified diagnostic archive structures; do not claim installed-host execution."""
import json
from zipfile import ZipFile
from debug_archive import verify
from runtime_profile import ROOT

HOSTS=("chatgpt","codex","copilot")
def assess(paths):
    if not isinstance(paths,list) or len(paths)!=len(HOSTS):raise ValueError("One archive per host category required")
    hosts={};versions=set();scopes=set()
    for path in paths:
        verify(path)
        with ZipFile(path) as z:
            c=json.loads(z.read("configuration.json"));e=json.loads(z.read("environment.json"))
            checks=json.loads(z.read("local-checks.json"));defects=json.loads(z.read("defects.json"))
        if c["host"] not in HOSTS or c["host"] in hosts:raise ValueError("Distinct supported host categories required")
        versions.add(e["plugin_version"]);scopes.add((c["mode"],c["scope"],tuple(c["commands"]),c["format"]))
        binding={"session":"session_binding","report":"report_binding"}.get(c["scope"])
        statuses={r["check"]:r["status"] for r in checks}
        hosts[c["host"]]={"local_binding":statuses.get(binding,"not_run"),"installation":statuses.get("installation","unknown"),
                          "defects":len(defects)}
    current=json.loads((ROOT/"plugin.json").read_text())["version"]
    same_build_candidate=versions=={current} and len(scopes)==1
    return {"status":"recorded_comparison_candidate" if same_build_candidate else "blocked",
            "hosts":hosts,"same_version_and_scope":same_build_candidate,
            "host_acceptance":"not_established","publication_approval":False,
            "scope":"Archive integrity and declared host categories only; same version does not establish exact archive identity or authentic host invocation."}
