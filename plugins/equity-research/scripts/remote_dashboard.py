"""Read-only operator dashboard; never displays secret material or claims deployment."""
import argparse,html,json
from research_service import ResearchService
from remote_auth import Registry
from signed_delivery import Signer

def inspect(registry_path,key_path):
    registry=Registry.load(registry_path);signer=Signer.load(key_path)
    status=ResearchService().status()
    return {"package_version":status["identity"]["plugin_version"],"package_sha256":status["identity"]["package_sha256"],
            "runtime_profile":status["profile"],"configured_principals":len(registry.records),"signing_key_fingerprint":signer.key_id,
            "transport":"HTTPS private beta candidate","qualification":"run actual qualify_runtime",
            "storage":"ephemeral","oauth":"not_implemented","deployment":"not_checked","host_acceptance":"not_established"}
def render(row):
    body="".join("<tr><th>"+html.escape(str(k))+"</th><td>"+html.escape(str(v))+"</td></tr>" for k,v in row.items())
    return '<!doctype html><html lang="en"><meta charset="utf-8"><title>Equity Research readiness</title><style>body{font:16px system-ui;max-width:800px;margin:3em auto}th,td{text-align:left;padding:10px;border-bottom:1px solid #ddd;overflow-wrap:anywhere}</style><h1>Equity Research readiness</h1><p>Local configuration inspection only.</p><table>'+body+"</table></html>"
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--registry",required=True);p.add_argument("--signing-key",required=True);p.add_argument("--html",action="store_true");a=p.parse_args()
    row=inspect(a.registry,a.signing_key);print(render(row) if a.html else json.dumps(row,indent=2))
if __name__=="__main__":main()
