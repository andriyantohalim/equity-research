import asyncio,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from remote_transport import Boundary,MAX_BODY
class BoundaryTests(unittest.TestCase):
    def call(self,*,scheme="https",host=b"mcp.example.test",token=b"Bearer fixture",body=b"{}",method="POST"):
        sent=[]
        async def app(scope,receive,send):
            self.assertEqual((await receive())["body"],body)
            await send({"type":"http.response.start","status":200,"headers":[]})
        async def receive():return {"type":"http.request","body":body}
        async def send(msg):sent.append(msg)
        scope={"type":"http","scheme":scheme,"path":"/mcp","method":method,"headers":[(b"host",host),(b"authorization",token)]}
        asyncio.run(Boundary(app,host="mcp.example.test",authorize=lambda x:x==b"Bearer fixture")(scope,receive,send))
        return sent[0]["status"]
    def test_fail_closed(self):
        self.assertEqual(self.call(),200)
        self.assertEqual(self.call(scheme="http"),403)
        self.assertEqual(self.call(host=b"evil.test"),403)
        self.assertEqual(self.call(token=b"bad"),401)
        self.assertEqual(self.call(method="GET"),405)
        self.assertEqual(self.call(body=b"x"*(MAX_BODY+1)),413)
