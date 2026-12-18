"""Sign/verify an exact private desktop candidate inventory with an operator-held Ed25519 key.
This is detached content signing, not OS code signing, notarization, or publication.
"""
import argparse,base64,hashlib,json,re
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey,Ed25519PublicKey
from cryptography.exceptions import InvalidSignature

SIGNATURE="distribution-signature.json"
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(row):return json.dumps(row,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()
def bounded(path,limit):
    if path.is_symlink() or not path.is_file() or path.stat().st_size>limit:raise ValueError("bounded regular file required")
    return path.read_bytes()
def inventory(root):
    if root.is_symlink() or not root.is_dir():raise ValueError("candidate directory required")
    files={};total=0;seen=set()
    for path in sorted(root.rglob("*")):
        if path.is_symlink():raise ValueError("symlink not allowed")
        if path.is_dir():continue
        rel=path.relative_to(root).as_posix()
        if rel==SIGNATURE:continue
        if not re.fullmatch(r"[A-Za-z0-9_.\-/]+",rel) or rel.casefold() in seen or len(files)>=5000:raise ValueError("invalid inventory")
        data=bounded(path,128<<20);total+=len(data)
        if total>256<<20:raise ValueError("candidate too large")
        seen.add(rel.casefold());files[rel]={"sha256":sha(data),"bytes":len(data)}
    if "candidate-receipt.json" not in files:raise ValueError("candidate receipt missing")
    return files
def key_fingerprint(key):return sha(key.public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw))
def payload(root,revision):
    if not re.fullmatch(r"[a-f0-9]{40}",revision):raise ValueError("exact source revision required")
    receipt=json.loads(bounded(root/"candidate-receipt.json",4<<20))
    if receipt.get("status")!="private_candidate" or receipt.get("host_acceptance")!="not_established":raise ValueError("private candidate required")
    files=inventory(root)
    if receipt["members"]!={name:row["sha256"] for name,row in files.items() if name!="candidate-receipt.json"}:raise ValueError("candidate inventory differs from receipt")
    return {"schema":1,"revision":revision,"target":receipt["target"],"host":receipt["host"],"status":"private_candidate","host_acceptance":"not_established","files":files}
def sign(root,revision,private_key_path,reviewed_public_fingerprint):
    root=Path(root)
    key_path=Path(private_key_path).resolve()
    if root.resolve()==key_path or root.resolve() in key_path.parents:raise ValueError("keep signing key outside distribution")
    key=serialization.load_pem_private_key(bounded(key_path,32<<10),password=None)
    if not isinstance(key,Ed25519PrivateKey) or key_fingerprint(key.public_key())!=reviewed_public_fingerprint:raise ValueError("reviewed Ed25519 key required")
    record=payload(root,revision)
    envelope={"payload":record,"key_fingerprint":reviewed_public_fingerprint,"signature":base64.b64encode(key.sign(canonical(record))).decode()}
    with (root/SIGNATURE).open("x",encoding="utf-8") as f:json.dump(envelope,f,indent=2);f.write("\n")
    return {"status":"signed_private_candidate","fingerprint":reviewed_public_fingerprint,"host_acceptance":"not_established"}
def verify(root,public_key_path,reviewed_public_fingerprint,revision):
    root=Path(root)
    key=serialization.load_pem_public_key(bounded(Path(public_key_path),32<<10))
    if not isinstance(key,Ed25519PublicKey) or key_fingerprint(key)!=reviewed_public_fingerprint:raise ValueError("untrusted verification key")
    envelope=json.loads(bounded(root/SIGNATURE,4<<20))
    if set(envelope)!={"payload","key_fingerprint","signature"} or envelope["key_fingerprint"]!=reviewed_public_fingerprint:raise ValueError("invalid signature envelope")
    try:key.verify(base64.b64decode(envelope["signature"],validate=True),canonical(envelope["payload"]))
    except (InvalidSignature,ValueError) as exc:raise ValueError("invalid candidate signature") from exc
    if envelope["payload"]!=payload(root,revision):raise ValueError("candidate content or revision changed")
    return {"status":"signature_verified_candidate","revision":revision,"host_acceptance":"not_established"}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=("sign","verify"));p.add_argument("--root",required=True);p.add_argument("--revision",required=True);p.add_argument("--key",required=True);p.add_argument("--trusted-fingerprint",required=True)
    a=p.parse_args();fn=sign if a.action=="sign" else verify
    args=(a.root,a.revision,a.key,a.trusted_fingerprint) if a.action=="sign" else (a.root,a.key,a.trusted_fingerprint,a.revision)
    print(json.dumps(fn(*args),indent=2))
if __name__=="__main__":main()
