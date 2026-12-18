"""Private beta HTTPS transport. Authentication adapter mandatory; no public startup."""
import asyncio
import re
from pathlib import Path
MAX_BODY=2_100_000

async def reject(send,status):
    await send({"type":"http.response.start","status":status,"headers":[(b"content-type",b"application/json"),(b"cache-control",b"no-store")]})
    await send({"type":"http.response.body","body":b'{"error":"request_rejected"}'})

class Boundary:
    def __init__(self,app,*,host,authorize):
        if not isinstance(host,str) or not re.fullmatch(r"[a-zA-Z0-9.-]+(?::[0-9]{1,5})?",host) or not callable(authorize):
            raise ValueError("Exact host and authentication adapter required")
        self.app=app;self.host=host.lower().encode("ascii");self.authorize=authorize
    async def __call__(self,scope,receive,send):
        if scope["type"]=="lifespan":return await self.app(scope,receive,send)
        if scope["type"]!="http":return
        headers=scope["headers"]
        def values(key):return [v for k,v in headers if k.lower()==key]
        if scope.get("scheme")!="https" or values(b"host")!=[self.host] or values(b"origin") not in ([],[b"https://"+self.host]):
            return await reject(send,403)
        if scope.get("path")!="/mcp" or scope.get("method")!="POST":
            return await reject(send,405)
        if values(b"mcp-session-id"):return await reject(send,400)
        auth=values(b"authorization")
        if len(auth)!=1 or not self.authorize(auth[0]):return await reject(send,401)
        body=bytearray()
        try:
            async with asyncio.timeout(15):
                while True:
                    event=await receive()
                    if event["type"]!="http.request":return
                    body.extend(event.get("body",b""))
                    if len(body)>MAX_BODY:return await reject(send,413)
                    if not event.get("more_body",False):break
        except TimeoutError:return await reject(send,408)
        sent=False
        async def replay():
            nonlocal sent
            if not sent:
                sent=True;return {"type":"http.request","body":bytes(body),"more_body":False}
            return await receive()
        async def no_cache(event):
            if event["type"]=="http.response.start":
                event=dict(event,headers=[(k,v) for k,v in event.get("headers",[]) if k.lower()!=b"cache-control"]+[(b"cache-control",b"no-store")])
            await send(event)
        await self.app(scope,replay,no_cache)

def build_http(application,*,host,authorize):
    from equity_mcp_server import build
    from mcp.server.transport_security import TransportSecuritySettings
    security=TransportSecuritySettings(allowed_hosts=[host],allowed_origins=["https://"+host])
    app=build(application).streamable_http_app(stateless_http=True,json_response=True,transport_security=security)
    return Boundary(app,host=host,authorize=authorize)

def serve(app,*,bind,port,certificate,key):
    import uvicorn
    if not all(Path(x).is_file() for x in (certificate,key)):raise ValueError("TLS certificate and key required")
    uvicorn.run(app,host=bind,port=port,ssl_certfile=certificate,ssl_keyfile=key,
                workers=1,proxy_headers=False,access_log=False,limit_concurrency=8,timeout_keep_alive=5)
