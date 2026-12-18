"""Bound concurrent authenticated exchanges and per-principal request rates."""
import time
from threading import Lock
from remote_transport import reject
from remote_auth import principal

class Limits:
    def __init__(self,app,*,clock=time.monotonic,per_minute=30,concurrency=2):
        self.app=app;self.clock=clock;self.rate=per_minute;self.concurrency=concurrency
        self.lock=Lock();self.active=0;self.inflight=set();self.buckets={}
    def acquire(self,key):
        with self.lock:
            now=self.clock();start,count=self.buckets.get(key,(now,0))
            if now-start>=60:start,count=now,0
            if count>=self.rate or self.active>=self.concurrency or key in self.inflight:return False
            self.buckets[key]=(start,count+1);self.active+=1;self.inflight.add(key);return True
    def release(self,key):
        with self.lock:self.active-=1;self.inflight.remove(key)
    async def __call__(self,scope,receive,send):
        if scope["type"]=="lifespan":return await self.app(scope,receive,send)
        key=principal.get()
        if key is None:return await reject(send,401)
        if not self.acquire(key):return await reject(send,429)
        try:return await self.app(scope,receive,send)
        finally:self.release(key)
