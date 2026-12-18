"""Dependency-free structural checks; not full JSON Schema or host validation."""
import json
import re
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "plugins" / "equity-research"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    manifest = load(PACKAGE / "plugin.json")
    require(manifest["$schema"] == "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json", "Unexpected schema")
    require(manifest["name"] == PACKAGE.name, "Manifest name mismatch")
    require(bool(re.fullmatch(r"\d+\.\d+\.\d+", manifest["version"])), "Invalid starter version")
    require(bool(manifest["description"].strip()), "Missing description")
    fallback = load(PACKAGE / ".codex-plugin" / "plugin.json")
    for key in ("name", "version", "description"):
        require(fallback.get(key) == manifest[key], f"Codex compatibility manifest mismatch: {key}")
    require(fallback.get("skills") == "./skills/", "Codex compatibility skills path missing or wrong")
    require((PACKAGE / fallback["skills"]).resolve() == (PACKAGE / "skills").resolve(), "Codex skills path resolves incorrectly")
    require("com.openai" not in manifest.get("extensions", {}), "OpenAI extension takes precedence over the compatibility manifest; review discovery configuration")
    import sys
    sys.path.insert(0, str(PACKAGE / "scripts"))
    from plugin_compatibility import check as check_compatibility
    require(check_compatibility(PACKAGE)["onboarding_skill"] == "./skills/equity-research-setup/SKILL.md", "Missing onboarding skill registration")
    interface = fallback.get("interface", {})
    for key, name in (("logo", "icon-512.png"), ("composerIcon", "icon-128.png")):
        require(interface.get(key) == f"./assets/{name}", f"Incorrect icon reference: {key}")
    for size in (32, 128, 512, 1024):
        icon = PACKAGE / "assets" / f"icon-{size}.png"
        require(icon.is_file(), f"Missing icon: {icon}")
        data = icon.read_bytes()
        require(len(data) >= 33 and data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR", f"Invalid PNG header: {icon}")
        require(struct.unpack(">II", data[16:24]) == (size, size), f"Wrong icon dimensions: {icon}")
    require((PACKAGE / "assets" / "icon.svg").is_file(), "Missing master icon")
    for path in (".agents/plugins/marketplace.json", ".github/plugin/marketplace.json"):
        catalog = load(ROOT / path)
        entry = next(e for e in catalog["plugins"] if e["name"] == manifest["name"])
        require(catalog["name"] == manifest["name"], f"Marketplace name mismatch: {path}")
        source = entry["source"]
        if isinstance(source, dict):
            require(source.get("source") == "local", f"Expected local marketplace source: {path}")
            source = source["path"]
        require(source.startswith("./"), f"Expected relative marketplace source: {path}")
        require((ROOT / source).resolve() == PACKAGE.resolve(), f"Wrong package path: {path}")
        if "version" in entry:
            require(entry["version"] == manifest["version"], f"Version mismatch: {path}")
    skills = sorted((PACKAGE / "skills").glob("*/SKILL.md"))
    required = {"equity-research-setup", "equity-research-debug", "equity-research-feedback", "provider-capability-discovery", "equity-research-configuration", "equity-corporate-event-analysis", "equity-regulatory-guardrails", "equity-data-provider", "economic-calendar", "equity-calendar", "market-regime-analysis", "equity-ticker-search", "equity-data-acquisition", "equity-data-validation", "fundamental-analysis", "business-analysis", "equity-valuation", "technical-analysis", "equity-visualization", "equity-report-generation", "equity-research-orchestrator", "equity-research-smoke-test", "equity-news-analysis", "equity-sentiment-analysis", "macroeconomic-analysis", "equity-risk-analysis", "investment-thesis-analysis", "equity-research-quality-review", "equity-research-guardrails", "equity-dividend-analysis", "equity-competitive-analysis", "equity-industry-analysis", "equity-financial-health-analysis", "analyst-consensus-analysis", "credit-risk-analysis", "earnings-quality-analysis", "equity-screener", "financial-distress-analysis", "financial-trend-analysis", "fundamental-scorecard", "peer-comparison", "risk-reward-analysis", "equity-capital-allocation-analysis", "equity-economic-profit-analysis", "equity-historical-valuation-analysis", "equity-growth-quality-analysis", "equity-factor-analysis", "equity-bank-analysis", "equity-reit-analysis", "equity-monte-carlo-valuation"}
    discovered = {skill.parent.name for skill in skills}
    require(required <= discovered, f"Missing required skills: {sorted(required - discovered)}")
    for directory in (PACKAGE / "skills").iterdir():
        if directory.is_dir():
            require((directory / "SKILL.md").is_file(), f"Missing SKILL.md: {directory}")
    for skill in skills:
        body = skill.read_text(encoding="utf-8")
        require(body.startswith("---\n"), f"Missing frontmatter: {skill}")
        parts = body.split("---", 2)
        require(len(parts) == 3, f"Unclosed frontmatter: {skill}")
        fields = parts[1]
        require(bool(re.search(r"^name: " + re.escape(skill.parent.name) + r"$", fields, re.M)), f"Skill name mismatch: {skill}")
        require(bool(re.search(r"^description: \S", fields, re.M)), f"Missing description: {skill}")
    from sync_skill_policies import sync
    sync(PACKAGE)
    from sync_documentation import sync as sync_docs
    sync_docs(ROOT)
    from validate_package_paths import check
    check(PACKAGE)
    print(f"Package checks passed (v{manifest['version']}, {len(skills)} skill(s), portable + Codex + Copilot).")


if __name__ == "__main__":
    main()
