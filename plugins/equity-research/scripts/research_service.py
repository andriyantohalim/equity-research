"""Shared execution façade. Paths are trusted server-owned paths, never tool inputs."""
from runtime_profile import doctor
from runtime_qualification import qualify
from execution_receipt import execution_identity
from research_session import execute,verify_session
from qualified_report import produce
from delivery_gate import report

class ResearchService:
    def status(self):
        runtime=doctor()
        return {"identity":execution_identity(),"profile":runtime["profile"],
                "supported_python":runtime["supported_python"],
                "status":"candidate","host_acceptance":"not_established"}
    def qualify(self,*,exports=False):
        result=qualify(exports=exports)
        ready=result["core_qualified"] and (not exports or result["export_qualified"])
        return {"status":"ready" if ready else "blocked","identity":execution_identity(),
                "runtime":{k:result[k] for k in ("profile","core_qualified","export_qualified","execution")},
                "synthetic_sha256":result.get("fundamentals_sha256"),"host_acceptance":"not_established"}
    def analyze(self,source,destination,commands):
        result=execute(source,destination,commands)
        if result["status"]!="completed":return {"status":"blocked"}
        return verify_session(source,destination,commands)
    def generate(self,source,destination,request,*,fmt,evidence=None):
        result=produce(source,destination,request,fmt=fmt,evidence=evidence)
        if result["status"]!="completed":return {"status":"blocked","delivery_state":"withheld"}
        return report(source,destination,request,fmt=fmt,evidence=evidence)
    def verify(self,source,destination,request,*,fmt,evidence=None):
        return report(source,destination,request,fmt=fmt,evidence=evidence)
