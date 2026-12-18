"""Optional host adapter: no automatic registration, installs, research or network."""
import argparse,json
from installed_identity import identify
from setup_state import load
from runtime_profile import ROOT

def hint(*,enabled=False,plugin_selected=False,state_root=None,host_digest=None):
    # Host adapter must explicitly signal selection; unrelated sessions are silent.
    if enabled is not True or plugin_selected is not True:
        return {"status":"silent","action":"none"}
    if state_root is None or host_digest is None:
        return {"status":"setup_hint","action":"offer_setup"}
    try:
        state=load(state_root,identify(ROOT)["content_sha256"],host_digest)
    except (OSError,ValueError,TypeError,KeyError):
        return {"status":"setup_hint","action":"offer_repair"}
    return {"status":"setup_hint","action":"recheck_at_first_analytical_use" if state["state"]=="ready" else "offer_setup",
            "state":state["state"],"qualified":False}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--enabled",action="store_true")
    p.add_argument("--plugin-selected",action="store_true");p.add_argument("--state-root");p.add_argument("--host-digest")
    a=p.parse_args()
    result=hint(enabled=a.enabled,plugin_selected=a.plugin_selected,state_root=a.state_root,host_digest=a.host_digest)
    if result["status"]!="silent":print(json.dumps(result))
    return 0
if __name__=="__main__":raise SystemExit(main())
