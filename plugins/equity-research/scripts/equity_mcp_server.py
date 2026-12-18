"""Explicit single-user local MCP server. Only stdio is enabled."""
import argparse
import sys
from mcp_application import Application
from service_contracts import response

def build(app):
    from mcp.server.mcpserver import MCPServer
    server=MCPServer("equity-research",version="1.0.0",instructions="General research only. Do not invent execution or provider authorization. Local stdio only.")
    @server.tool()
    def runtime_status()->dict:
        """Inspect the actual local package and runtime; not qualification."""
        try:return app.runtime_status()
        except (OSError,ValueError,KeyError,TypeError,ImportError):return response("blocked",error="runtime_unavailable")
    @server.tool()
    def qualify_runtime(exports:bool=False)->dict:
        """Execute the bundled offline synthetic runtime qualification."""
        try:return app.qualify_runtime(exports)
        except (OSError,ValueError,KeyError,TypeError,ImportError):return response("blocked",error="qualification_unavailable")
    @server.tool()
    def setup_status()->dict:
        """Read-only setup guidance; never installs software or authorizes providers."""
        try:return app.setup_status()
        except (OSError,ValueError,KeyError,TypeError,ImportError):return response("blocked",error="setup_unavailable")
    @server.tool()
    def create_research_session()->dict:
        """Create an isolated temporary research session for this process."""
        try:return app.create_research_session()
        except (OSError,ValueError):return response("blocked",error="session_unavailable")
    @server.tool()
    def get_research_session(session:str)->dict:
        """Inspect a session by its opaque identifier."""
        try:return app.get_research_session(session)
        except (OSError,ValueError):return response("blocked",error="session_unavailable")
    @server.tool()
    def ingest_research_data(session:str,snapshot:dict)->dict:
        """Validate a caller-supplied canonical snapshot. No live source retrieval."""
        try:return app.ingest_research_data(session,snapshot)
        except (OSError,ValueError,KeyError,TypeError,RecursionError):return response("blocked",error="invalid_evidence")
    @server.tool()
    def acquire_supplied_data(session:str,seed:dict,packets:dict)->dict:
        """Merge explicit caller-supplied financials/prices packets using the existing acquisition engine."""
        try:return app.acquire_supplied_data(session,seed,packets)
        except (OSError,ValueError,KeyError,TypeError,RecursionError):return response("blocked",error="invalid_evidence")
    @server.tool()
    def run_research_pipeline(session:str,commands:list[str])->dict:
        """Execute explicit supported deterministic analytics. No advanced consent or recommendation."""
        try:return app.run_research_pipeline(session,commands)
        except (OSError,ValueError,KeyError,TypeError,ImportError):return response("blocked",error="analysis_unavailable")
    @server.tool()
    def get_analysis_result(session:str,analysis_id:str,command:str)->dict:
        """Retrieve a verified calculated result from this session."""
        try:return app.get_analysis_result(session,analysis_id,command)
        except (OSError,ValueError,KeyError,TypeError,ImportError):return response("blocked",error="analysis_unavailable")
    @server.tool()
    def review_research(session:str,format:str,features:list[str],evidence:dict|None=None)->dict:
        """Review selected standard scope and supplied canonical narratives/evidence; not independent review."""
        try:return app.review_research(session,format,features,evidence)
        except (OSError,ValueError,KeyError,TypeError,ImportError,RecursionError):return response("blocked",error="review_unavailable")
    @server.tool()
    def generate_report(session:str,review_id:str)->dict:
        """Generate and locally verify a reviewed standard-scope report."""
        try:return app.generate_report(session,review_id)
        except (OSError,ValueError,KeyError,TypeError,ImportError):return response("blocked",error="report_unavailable",delivery_state="withheld")
    @server.tool()
    def verify_report(session:str,report_id:str)->dict:
        """Repeat canonical artifact, receipt and evidence verification."""
        try:return app.verify_report(session,report_id)
        except (OSError,ValueError,KeyError,TypeError,ImportError):return response("blocked",error="report_unavailable",delivery_state="withheld")
    @server.tool()
    def get_report(session:str,report_id:str,offset:int=0)->dict:
        """Read bounded base64 chunks of an already verified local artifact. Client must assemble and check SHA-256."""
        try:return app.get_report(session,report_id,offset)
        except (OSError,ValueError,KeyError,TypeError):return response("blocked",error="report_unavailable",delivery_state="withheld")
    return server

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.parse_args()
    try:
        app=Application()
        try:build(app).run(transport="stdio")
        finally:app.close()
        return 0
    except ImportError:
        print("Optional reviewed MCP SDK environment required.",file=sys.stderr)
        return 2
if __name__=="__main__":raise SystemExit(main())
