"""Explicit private beta HTTPS server; one process, configured principals only."""
import argparse
from remote_auth import Registry,Partition,IdentityScope
from remote_transport import build_http,serve
from signed_delivery import Signer,SignedApplication
from remote_limits import Limits

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("host","certificate","key","registry","signing-key"):parser.add_argument("--"+key,required=True)
    parser.add_argument("--bind",default="127.0.0.1")
    parser.add_argument("--port",type=int,default=8443)
    args=parser.parse_args()
    registry=Registry.load(args.registry);signer=Signer.load(args.signing_key)
    partition=Partition(registry,factory=lambda owner:SignedApplication(owner,signer))
    try:
        app=IdentityScope(Limits(build_http(partition,host=args.host,authorize=registry.authenticate)),registry)
        serve(app,bind=args.bind,port=args.port,certificate=args.certificate,key=args.key)
    finally:partition.close()
if __name__=="__main__":main()
