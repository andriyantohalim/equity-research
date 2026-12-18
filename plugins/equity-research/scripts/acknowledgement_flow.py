"""Bind an actual host-observed subsequent user turn to a frozen report request.

Local records are not authenticated host messages. Never synthesize consent.
"""
from capability_gate import configure,request_digest,decide,NOTICE_VERSION,NOTICE,ACCEPT
from guardrail_engine import digest

def prepare(request,conversation_id,notice_turn):
    if not isinstance(conversation_id,str) or not conversation_id.strip() or len(conversation_id)>256 or type(notice_turn) is not int or notice_turn<0:
        raise ValueError("Bounded conversation and notice turn required")
    canonical=configure(**request)
    if canonical["profile"]!="advanced_research":raise ValueError("Advanced scope required")
    return {"version":1,"conversation_id":conversation_id,"notice_turn":notice_turn,
            "request_sha256":request_digest(canonical),"notice_version":NOTICE_VERSION,
            "notice":NOTICE,"required_reply":ACCEPT}

def observe(request,pending,reply):
    expected=prepare(request,pending["conversation_id"],pending["notice_turn"])
    if pending!=expected:raise ValueError("Notice or selected scope changed")
    if (not isinstance(reply,dict) or set(reply)!={"conversation_id","turn","role","text"}
        or reply["conversation_id"]!=pending["conversation_id"] or type(reply["turn"]) is not int
        or reply["turn"]<=pending["notice_turn"] or reply["role"]!="user" or reply["text"]!=ACCEPT):
        raise ValueError("Actual subsequent exact user reply required")
    acknowledgement={"notice_version":NOTICE_VERSION,"request_sha256":pending["request_sha256"],"user_reply":reply["text"]}
    if decide(request,acknowledgement)["status"]!="permitted":raise ValueError("Scope not permitted")
    return acknowledgement,{"status":"permitted","request_sha256":pending["request_sha256"],
                            "notice_version":NOTICE_VERSION,"observation_sha256":digest(reply),
                            "scope":"Host-supplied turn evidence; message authorship not authenticated."}

def gate(request,pending=None,reply=None):
    if request["profile"]=="standard_research":
        if pending is not None or reply is not None:raise ValueError("Unexpected acknowledgement")
        result=decide(request)
        return None,{"status":result["status"],"request_sha256":result["request_sha256"]}
    if pending is None or reply is None:raise ValueError("Acknowledgement required")
    return observe(request,pending,reply)

def main():
    import argparse
    import json
    from pathlib import Path
    from security_guard import read_json
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--configuration",required=True);p.add_argument("--conversation-id",required=True)
    p.add_argument("--notice-turn",required=True,type=int);p.add_argument("--out",required=True)
    args=p.parse_args()
    try:
        result=prepare(read_json(args.configuration),args.conversation_id,args.notice_turn)
        with Path(args.out).open("x",encoding="utf-8") as f:json.dump(result,f,indent=2)
        print(json.dumps({"status":"acknowledgement_required","notice":NOTICE,"required_reply":ACCEPT}))
        return 0
    except (ValueError,KeyError,TypeError,OSError):return 2
if __name__=="__main__":raise SystemExit(main())
