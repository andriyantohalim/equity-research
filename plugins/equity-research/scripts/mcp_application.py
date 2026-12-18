"""Transport-neutral MCP application; no ambient host permissions."""
from threading import RLock
from service_backend import select_backend,capabilities
from service_contracts import response
from service_sessions import Sessions

class Application:
    def __init__(self,backend=None):
        self.backend=backend if backend is not None else select_backend()
        self.lock=RLock()
        self.sessions=Sessions()
    def runtime_status(self):
        with self.lock:
            record=self.backend.status()
            return response("candidate",identity=record["identity"],profile=record["profile"],
                            supported_python=record["supported_python"],capabilities=capabilities())

    def qualify_runtime(self,exports=False):
        if type(exports) is not bool:raise ValueError("Explicit boolean required")
        with self.lock:
            row=self.backend.qualify(exports=exports)
            return response(row["status"],identity=row["identity"],runtime=row["runtime"],
                            synthetic_sha256=row["synthetic_sha256"],scope="local_synthetic_execution")
    def setup_status(self):
        row=self.runtime_status()
        return response("candidate",runtime=row,actions=["qualify_runtime"],
                        automatic_install=False,remote="not_configured",
                        provider_authorization="not_granted",host_acceptance_note="Local process is not installed-host acceptance")

    def create_research_session(self):
        with self.lock:return response("completed",**self.sessions.summary(self.sessions.create()))
    def get_research_session(self,session):
        with self.lock:return response("completed",**self.sessions.summary(session))
    def close(self):
        with self.lock:self.sessions.close()

    def ingest_research_data(self,session,snapshot):
        from service_ingestion import ingest
        with self.lock:
            row=self.sessions.get(session)
            return response("completed",session=session,provenance=ingest(row,snapshot))
    def acquire_supplied_data(self,session,seed,packets):
        from service_ingestion import combine,ingest
        with self.lock:
            row=self.sessions.get(session)
            if row["state"]!="empty":raise ValueError("Session already contains evidence")
            snapshot,provenance=combine(seed,packets)
            return response("completed",session=session,provenance=ingest(row,snapshot,provenance))

    def run_research_pipeline(self,session,commands):
        from service_contracts import AnalysisRequest
        from service_analytics import run
        request=AnalysisRequest.parse({"session":session,"commands":commands})
        with self.lock:return run(self.backend,self.sessions.get(session),request)
    def get_analysis_result(self,session,analysis_id,command):
        from service_analytics import result
        with self.lock:return result(self.sessions.get(session),analysis_id,command)

    def review_research(self,session,format,features,evidence=None):
        from service_contracts import ReportRequest
        from service_review import review
        request=ReportRequest.parse({"session":session,"format":format,"features":features})
        with self.lock:return review(self.sessions.get(session),request,evidence)

    def generate_report(self,session,review_id):
        from service_reports import generate
        with self.lock:return generate(self.backend,self.sessions.get(session),review_id)
    def verify_report(self,session,report_id):
        from service_reports import verify
        with self.lock:return verify(self.backend,self.sessions.get(session),report_id)
    def get_report(self,session,report_id,offset=0):
        from service_reports import retrieve
        with self.lock:return retrieve(self.sessions.get(session),report_id,offset)
