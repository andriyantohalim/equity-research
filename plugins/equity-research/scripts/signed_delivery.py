"""Server-attested delivery evidence; not independent review or investment advice."""
import base64,hashlib,json,time
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey,Ed25519PublicKey
from cryptography.exceptions import InvalidSignature
from mcp_application import Application
from service_contracts import new_id

TTL=3600
def canonical(row):
    return json.dumps(row,sort_keys=True,separators=(",",":"),allow_nan=False).encode()

class Signer:
    def __init__(self,key,clock=time.time):
        if not isinstance(key,Ed25519PrivateKey):raise ValueError("Ed25519 key required")
        self.key=key;self.clock=clock;self.instance=new_id()
        self.public=key.public_key().public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw)
        self.key_id=hashlib.sha256(self.public).hexdigest()
    @classmethod
    def load(cls,path):
        path=Path(path)
        if path.is_symlink() or not path.is_file() or path.stat().st_size>8192:raise ValueError("Invalid signing key file")
        return cls(serialization.load_pem_private_key(path.read_bytes(),password=None))
    def issue(self,owner,session,result):
        from execution_receipt import execution_identity
        now=int(self.clock())
        row={"version":1,"key_id":self.key_id,"instance":self.instance,"principal":owner,
             "session":session,"report_id":result["report_id"],"artifact_sha256":result["artifact_sha256"],
             "receipt_sha256":result["receipt_sha256"],"bytes":result["bytes"],"format":result["format"],
             "identity":execution_identity(),"issued_at":now,"expires_at":now+TTL,
             "scope":"server_attested_local_verification","rating":"NO_RATING"}
        return {"payload":row,"signature":base64.b64encode(self.key.sign(canonical(row))).decode()}
    def verify(self,envelope,owner,session,report):
        row=verify_signature(envelope,self.public,now=int(self.clock()))
        if (row["principal"],row["session"],row["report_id"],row["instance"])!=(owner,session,report,self.instance):
            raise ValueError("Receipt scope mismatch")
        return row

def verify_signature(envelope,public,*,now):
    if not isinstance(envelope,dict) or set(envelope)!={"payload","signature"}:raise ValueError("Invalid receipt")
    row=envelope["payload"]
    try:
        Ed25519PublicKey.from_public_bytes(public).verify(base64.b64decode(envelope["signature"],validate=True),canonical(row))
    except (InvalidSignature,TypeError,ValueError) as exc:raise ValueError("Invalid signature") from exc
    if row.get("key_id")!=hashlib.sha256(public).hexdigest() or row.get("version")!=1 or row.get("rating")!="NO_RATING" or type(row.get("issued_at")) is not int or type(row.get("expires_at")) is not int or not row["issued_at"]<=now<row["expires_at"] or row["expires_at"]-row["issued_at"]!=TTL:
        raise ValueError("Invalid or expired receipt")
    return row

class SignedApplication(Application):
    def __init__(self,owner,signer):
        super().__init__();self.owner=owner;self.signer=signer
    def runtime_status(self):
        result=super().runtime_status()
        result["capabilities"].update(transport="streamable_http",remote="private_beta",authentication="operator_bearer")
        return result
    def setup_status(self):
        result=super().setup_status()
        result.update(remote="private_beta",oauth="not_implemented")
        return result
    def generate_report(self,session,review_id):
        with self.lock:
            result=super().generate_report(session,review_id)
            if result.get("delivery_state")!="verified_engine_artifact":return result
            envelope=self.signer.issue(self.owner,session,result)
            self.sessions.get(session)["reports"][result["report_id"]]["signed_receipt"]=envelope
            return dict(result,signed_receipt=envelope,scope="server_attested_local_verification")
    def _receipt(self,session,report_id):
        from service_contracts import session_id
        entry=self.sessions.get(session)["reports"].get(session_id(report_id))
        if not entry or "signed_receipt" not in entry:raise ValueError("No signed report")
        envelope=entry["signed_receipt"]
        row=self.signer.verify(envelope,self.owner,session,report_id)
        if row["artifact_sha256"]!=entry["sha256"] or row["receipt_sha256"]!=entry["receipt_sha256"]:raise ValueError("Receipt mismatch")
        return envelope
    def verify_report(self,session,report_id):
        with self.lock:
            envelope=self._receipt(session,report_id)
            result=super().verify_report(session,report_id)
            return dict(result,signed_receipt=envelope,scope="server_attested_local_verification") if result["status"]=="hashes_match" else result
    def get_report(self,session,report_id,offset=0):
        with self.lock:
            self._receipt(session,report_id)
            return super().get_report(session,report_id,offset)
