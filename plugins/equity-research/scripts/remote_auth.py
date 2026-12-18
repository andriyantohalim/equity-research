"""Private beta credential registry. No OAuth or client-controlled identity."""
import hashlib,hmac,json,re
from contextvars import ContextVar
from pathlib import Path
from mcp_application import Application

principal=ContextVar("equity_principal",default=None)
MAX_USERS=8
class Registry:
    def __init__(self,records):
        if not isinstance(records,dict) or not 1<=len(records)<=MAX_USERS:raise ValueError("Bounded principal registry required")
        if any(not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}",k) or not isinstance(v,str) or not re.fullmatch(r"[0-9a-f]{64}",v) for k,v in records.items()) or len(set(records.values()))!=len(records):
            raise ValueError("Unique principal and token digest required")
        self.records=dict(records)
    @classmethod
    def load(cls,path):
        path=Path(path)
        if path.is_symlink() or not path.is_file() or path.stat().st_size>8192:raise ValueError("Invalid credential registry")
        return cls(json.loads(path.read_text(encoding="utf-8")))
    def authenticate(self,header):
        if not isinstance(header,bytes) or not re.fullmatch(rb"Bearer [A-Za-z0-9_-]{43,128}",header):return None
        digest=hashlib.sha256(header[7:]).hexdigest()
        result=None
        for key,expected in self.records.items():
            if hmac.compare_digest(digest,expected):result=key
        return result

class Partition:
    def __init__(self,registry,factory=None):
        self.apps={key:(factory(key) if factory else Application()) for key in registry.records}
    def __getattr__(self,name):
        if name.startswith("_") or name=="close":raise AttributeError(name)
        def call(*args,**kwargs):
            key=principal.get()
            if key not in self.apps:raise ValueError("No authenticated principal")
            return getattr(self.apps[key],name)(*args,**kwargs)
        return call
    def close(self):
        for app in self.apps.values():app.close()

class IdentityScope:
    def __init__(self,app,registry):self.app=app;self.registry=registry
    async def __call__(self,scope,receive,send):
        if scope["type"]=="lifespan":return await self.app(scope,receive,send)
        headers=[v for k,v in scope.get("headers",[]) if k.lower()==b"authorization"]
        key=self.registry.authenticate(headers[0]) if len(headers)==1 else None
        if key is None:
            from remote_transport import reject
            return await reject(send,401)
        token=principal.set(key)
        try:return await self.app(scope,receive,send)
        finally:principal.reset(token)
