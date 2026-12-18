"""Validate effective manifest configuration without asserting host support."""
import json
import re
from pathlib import Path, PurePosixPath

def check(root):
    root = Path(root).resolve()
    portable = json.loads((root/"plugin.json").read_text(encoding="utf-8"))
    legacy = json.loads((root/".codex-plugin/plugin.json").read_text(encoding="utf-8"))
    if portable.get("name") != "equity-research" or any(portable.get(k) != legacy.get(k) for k in ("name", "version", "description")):
        raise ValueError("Manifest mismatch")
    ext = portable.get("extensions", {})
    if not isinstance(ext, dict):
        raise ValueError("Invalid extensions")
    effective = ext.get("com.openai", legacy)
    if not isinstance(effective, dict) or effective.get("skills", "./skills/") != "./skills/":
        raise ValueError("Unsupported skill location")
    if "com.openai" in ext and effective.get("interface") != legacy.get("interface"):
        raise ValueError("OpenAI overlay presentation drift")
    skills = []
    for path in sorted((root/"skills").glob("*/SKILL.md")):
        if path.is_symlink() or path.parent.is_symlink():
            raise ValueError("Symlinked skill")
        body = path.read_text(encoding="utf-8")
        if not body.startswith("---\n") or not re.search(r"^name: "+re.escape(path.parent.name)+r"$", body.split("---", 2)[1], re.M):
            raise ValueError("Invalid skill frontmatter")
        skills.append(path.parent.name)
    target = effective.get("onboardingSkill")
    if target is not None:
        if not isinstance(target, str) or not re.fullmatch(r"\./skills/[a-z0-9-]+/SKILL\.md", target):
            raise ValueError("Invalid onboarding target")
        if PurePosixPath(target).parts[1] not in skills:
            raise ValueError("Missing onboarding skill")
    return {"status": "compatible_candidate", "skills": skills, "onboarding_skill": target,
            "host_acceptance": "not_established"}
