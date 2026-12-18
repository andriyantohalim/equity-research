"""Single-user process-local sessions. No client-selected filesystem paths."""
from pathlib import Path
from tempfile import TemporaryDirectory
from service_contracts import MAX_SESSIONS,new_id,session_id

class Sessions:
    def __init__(self):
        self.workspace=TemporaryDirectory(prefix="equity-mcp-")
        self.root=Path(self.workspace.name).resolve()
        self.rows={}
    def create(self):
        if len(self.rows)>=MAX_SESSIONS:raise ValueError("Session capacity reached")
        key=new_id()
        folder=self.root/key
        folder.mkdir(mode=0o700)
        self.rows[key]={"folder":folder,"state":"empty","snapshot_sha256":None,"provenance":None,
                        "analyses":{},"reviews":{},"reports":{}}
        return key
    def get(self,key):
        key=session_id(key)
        if key not in self.rows:raise ValueError("Unknown local research session")
        return self.rows[key]
    def summary(self,key):
        row=self.get(key)
        return {"session":key,"state":row["state"],"snapshot_sha256":row["snapshot_sha256"],
                "analysis_ids":sorted(row["analyses"]),"review_ids":sorted(row["reviews"]),
                "report_ids":sorted(row["reports"])}
    def close(self):
        self.rows.clear()
        self.workspace.cleanup()
