"""External setup state is a hint only; fresh runtime qualification is mandatory."""
import json
import os
import re
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATES = ("not_configured", "discovering", "awaiting_approval", "provisioning", "qualifying",
          "ready", "limited", "repair_required", "requalification_required", "blocked")
TRANSITIONS = {
    "not_configured": ("discovering",),
    "discovering": ("awaiting_approval", "qualifying", "limited", "blocked", "repair_required"),
    "awaiting_approval": ("provisioning", "limited", "blocked"),
    "provisioning": ("qualifying", "repair_required", "blocked"),
    "qualifying": ("ready", "limited", "repair_required", "blocked"),
    "ready": ("requalification_required", "discovering"),
    "limited": ("discovering", "requalification_required"),
    "repair_required": ("discovering",),
    "requalification_required": ("discovering", "qualifying"),
    "blocked": ("discovering",),
}

def _digest(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-f0-9]{64}", value):
        raise ValueError("Invalid setup identity")
    return value

def initial(package_digest, host_digest):
    return {"schema": 1, "state": "not_configured", "package_digest": _digest(package_digest),
            "host_digest": _digest(host_digest), "fresh_qualification_required": True}

def transition(record, target):
    if target not in TRANSITIONS.get(record.get("state"), ()):
        raise ValueError("Invalid setup transition")
    return dict(record, state=target, fresh_qualification_required=True)

def _file(state_root):
    root = Path(state_root).expanduser()
    if not root.is_absolute() or root.resolve() != root or root == ROOT or ROOT in root.parents or root in ROOT.parents:
        raise ValueError("Use a dedicated external setup state directory")
    path = root/"setup.json"
    if path.is_symlink():
        raise ValueError("Symlinked setup state")
    return path

def load(state_root, package_digest, host_digest):
    fresh = initial(package_digest, host_digest)
    path = _file(state_root)
    if not path.exists():
        return fresh
    try:
        if not path.is_file() or path.stat().st_size > 8192:
            raise ValueError("Invalid setup state")
        record = json.loads(path.read_text(encoding="utf-8"))
        if set(record) != set(fresh) or type(record["schema"]) is not int or record["schema"] != 1 or record["state"] not in STATES:
            raise ValueError("Invalid setup state")
        _digest(record["package_digest"])
        _digest(record["host_digest"])
        if any(record[k] != fresh[k] for k in ("package_digest","host_digest")):
            return dict(fresh, state="requalification_required")
        return dict(record, fresh_qualification_required=True)
    except (OSError, ValueError, KeyError, TypeError):
        return dict(fresh, state="repair_required")

def save(state_root, record):
    path = _file(state_root)
    clean = initial(record["package_digest"], record["host_digest"])
    if record.get("state") not in STATES:
        raise ValueError("Invalid setup state")
    clean["state"] = record["state"]
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, temp = tempfile.mkstemp(dir=path.parent, prefix=".setup-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(clean, stream, sort_keys=True)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)
