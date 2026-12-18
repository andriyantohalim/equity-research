"""Transport-independent backend contract; remote deployment deliberately disabled."""
from typing import Protocol
from research_service import ResearchService
from service_contracts import response

class Backend(Protocol):
    def status(self)->dict:...
    def qualify(self,*,exports:bool=False)->dict:...
    def analyze(self,source,destination,commands)->dict:...
    def generate(self,source,destination,request,*,fmt,evidence=None)->dict:...
    def verify(self,source,destination,request,*,fmt,evidence=None)->dict:...

def select_backend(mode="local")->Backend:
    if mode!="local":raise ValueError("Remote execution requires a separately authenticated deployment")
    return ResearchService()

def capabilities():
    return response("candidate",backend="local",transport="stdio",remote="not_configured",
                    supported_scopes=["standard_research"],provider_access="supplied_evidence_only",
                    qualification_required=True)
