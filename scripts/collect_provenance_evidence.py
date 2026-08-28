#!/usr/bin/env python3
"""Freeze reproducible provenance evidence without editing source repositories.

GitHub raw content is fetched read-only. API responses are retained verbatim,
including a rate-limit error when the unauthenticated endpoint cannot answer.
The script records that limitation instead of manufacturing a successful API
result. It is safe to rerun; it replaces only the audit evidence directory.
"""

from __future__ import annotations

import difflib
import hashlib
import json
import shutil
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "data" / "provenance-evidence"
INVENTORY = ROOT / "data" / "skills-inventory.json"
ECC_NAMES = {
    "api-design", "article-writing", "backend-patterns", "bun-runtime", "claude-api",
    "coding-standards", "content-engine", "crosspost", "deep-research",
    "dmux-workflows", "documentation-lookup", "e2e-testing", "eval-harness",
    "everything-claude-code-conventions", "exa-search", "fal-ai-media",
    "frontend-patterns", "frontend-slides", "investor-materials", "investor-outreach",
    "market-research", "nextjs-turbopack", "security-review", "strategic-compact",
    "tdd-workflow", "verification-loop", "video-editing", "x-api",
}
CUSTOM = {
    "engineering-framework": ("ricardoakinaga-dev/engineering-framework", "SKILL.md"),
    "orchestrate": ("ricardoakinaga-dev/orchestrate", "orchestrate/SKILL.md"),
    "gauntlet-loop": ("ricardoakinaga-dev/gauntlet-loop", "SKILL.md"),
}
REPO_ENDPOINTS = {
    "ricardo-ecc": "https://api.github.com/repos/ricardoakinaga-dev/everything-claude-code",
    "ecc-upstream": "https://api.github.com/repos/affaan-m/ECC",
    "engineering-framework": "https://api.github.com/repos/ricardoakinaga-dev/engineering-framework",
    "orchestrate": "https://api.github.com/repos/ricardoakinaga-dev/orchestrate",
    "gauntlet-loop": "https://api.github.com/repos/ricardoakinaga-dev/gauntlet-loop",
    "skills": "https://api.github.com/repos/ricardoakinaga-dev/skills",
    "andrej-karpathy-skills": "https://api.github.com/repos/ricardoakinaga-dev/andrej-karpathy-skills",
    "antigravity-awesome-skills": "https://api.github.com/repos/ricardoakinaga-dev/antigravity-awesome-skills",
}


def sha256(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def safe_name(value: str) -> str:
    return value.replace("/", "__").replace(".", "_").replace("-", "_")


def fetch(url: str) -> tuple[int | None, bytes, str | None]:
    request = urllib.request.Request(url, headers={"User-Agent": "skill-audit-provenance/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return response.status, response.read(), None
    except urllib.error.HTTPError as exc:
        try:
            body = exc.read()
        except Exception:
            body = b""
        return exc.code, body, str(exc)
    except Exception as exc:  # network state is an explicit evidence result
        return None, b"", f"{type(exc).__name__}: {exc}"


def write_bytes(path: Path, value: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(value)


def local_record(name: str, record: dict) -> dict:
    paths = [record["installed_path"]]
    if name == "engineering-framework":
        paths.append("/home/ricardo/.codex/skills/engineering-framework/SKILL.md")
    result = []
    for path_text in paths:
        path = Path(path_text)
        if path.exists():
            value = path.read_bytes()
            result.append({"path": path_text, "status": "VERIFIED", "sha256": sha256(value), "bytes": len(value), "lines": len(value.splitlines())})
        else:
            result.append({"path": path_text, "status": "MISSING"})
    return {"installed": result}


def remote_record(name: str, label: str, url: str, installed_bytes: bytes) -> dict:
    status, body, error = fetch(url)
    safe = safe_name(name) + "__" + label
    if status == 200:
        path = EVIDENCE / "raw" / f"{safe}.md"
        write_bytes(path, body)
        text = body.decode("utf-8", errors="replace")
        old = installed_bytes.decode("utf-8", errors="replace")
        diff = list(difflib.unified_diff(old.splitlines(), text.splitlines(), n=0))
        changed = sum(1 for line in diff if line.startswith(("+", "-")) and not line.startswith(("+++", "---")))
        return {"url": url, "http_status": status, "path": str(path.relative_to(ROOT)), "sha256": sha256(body), "bytes": len(body), "lines": len(text.splitlines()), "words": len(text.split()), "diff_changed_lines_vs_installed": changed, "hash_equal_to_installed": sha256(body) == sha256(installed_bytes)}
    error_path = EVIDENCE / "raw" / f"{safe}.error"
    write_bytes(error_path, body or (error or "no response").encode("utf-8"))
    return {"url": url, "http_status": status, "path": str(error_path.relative_to(ROOT)), "sha256": sha256(body or (error or "no response").encode("utf-8")), "error": error, "status": "UNKNOWN_OR_NOT_FOUND"}


def main() -> None:
    if EVIDENCE.exists():
        shutil.rmtree(EVIDENCE)
    (EVIDENCE / "raw").mkdir(parents=True)
    inventory = json.loads(INVENTORY.read_text(encoding="utf-8"))
    canonical: dict[str, dict] = {}
    for record in inventory["skills"]:
        # Prefer .agents, then Codex user, then system, matching the audit.
        if record["name"] not in canonical or record["root_kind"] == "agents-user-root":
            canonical[record["name"]] = record

    skills = []
    for name in sorted(canonical):
        record = canonical[name]
        installed = Path(record["installed_path"]).read_bytes()
        item = {"skill": name, **local_record(name, record), "remote": {}}
        if name in ECC_NAMES:
            source_name = "everything-claude-code" if name == "everything-claude-code-conventions" else name
            item["remote"]["ricardo_fork_current"] = remote_record(name, "ricardo_fork_current", f"https://raw.githubusercontent.com/ricardoakinaga-dev/everything-claude-code/main/.agents/skills/{source_name}/SKILL.md", installed)
            item["remote"]["upstream_current"] = remote_record(name, "upstream_current", f"https://raw.githubusercontent.com/affaan-m/ECC/main/skills/{source_name}/SKILL.md", installed)
            source_path = Path("/home/ricardo/everything-claude-code-codex-install/.agents/skills") / source_name / "SKILL.md"
            if source_path.exists():
                value = source_path.read_bytes()
                item["local_source_snapshot"] = {"path": str(source_path), "status": "VERIFIED", "sha256": sha256(value), "hash_equal_to_installed": sha256(value) == sha256(installed), "commit": "8bdf88e5ad8877bcd00a4aba7ccbfb50f235f10f"}
            else:
                item["local_source_snapshot"] = {"path": str(source_path), "status": "MISSING"}
        elif name in CUSTOM:
            repo, path = CUSTOM[name]
            item["remote"]["custom_current"] = remote_record(name, "custom_current", f"https://raw.githubusercontent.com/{repo}/main/{path}", installed)
        elif name == "vps-truth-source":
            item["local_lineage"] = {"path": "/home/ricardo/vps-truth", "status": "LIKELY_LINEAGE_NO_REMOTE", "head": "121c5455b764a7ca8c5becfbf8849dc0e06fadf5"}
        skills.append(item)

    api = {}
    for name, url in REPO_ENDPOINTS.items():
        status, body, error = fetch(url)
        path = EVIDENCE / "api" / f"{name}.json"
        write_bytes(path, body or (error or "no response").encode("utf-8"))
        api[name] = {"url": url, "http_status": status, "path": str(path.relative_to(ROOT)), "sha256": sha256(body or (error or "no response").encode("utf-8")), "error": error}
    compare_url = "https://api.github.com/repos/ricardoakinaga-dev/everything-claude-code/compare/affaan-m:main...main"
    status, body, error = fetch(compare_url)
    compare_path = EVIDENCE / "api" / "ecc-compare.json"
    write_bytes(compare_path, body or (error or "no response").encode("utf-8"))
    api["ecc_compare"] = {"url": compare_url, "http_status": status, "path": str(compare_path.relative_to(ROOT)), "sha256": sha256(body or (error or "no response").encode("utf-8")), "error": error}

    ledger = {
        "capture_type": "normalized_successful_read_only_queries_plus_frozen_raw_attempts",
        "observed_at": datetime.now(timezone.utc).isoformat(),
        "note": "The raw GitHub API endpoint became rate-limited after the initial successful queries. Raw content responses and current API failures are retained. Values below are a normalized ledger of successful earlier read-only queries, not a replacement for raw API payloads.",
        "successful_query_facts": {
            "ricardoakinaga-dev/everything-claude-code": {"fork": True, "parent": "affaan-m/ECC", "source": "affaan-m/ECC", "license": "MIT", "head": "1e8c7e7994223e0ff337d1626cd08e04a1ae67ed", "pushed_at": "2026-05-23T09:34:54Z"},
            "affaan-m/ECC": {"fork": False, "license": "MIT", "head": "5eddf1a3ffd311423be2d4ba7d26f7209c91b033", "pushed_at": "2026-08-28T01:14:39Z"},
            "ricardoakinaga-dev/engineering-framework": {"fork": False, "license": None, "head": "bb4b5a345f605ed00a29a7b2177b1bdac80f9e69", "first_commit": "3c351b5182e8e0b9ec81892d71fafe87be311422"},
            "ricardoakinaga-dev/orchestrate": {"fork": False, "license": None, "head": "848640d04a8ca973a8d9dff16602152e3e49b31b", "first_commit": "848640d04a8ca973a8d9dff16602152e3e49b31b"},
            "ricardoakinaga-dev/gauntlet-loop": {"fork": False, "license": None, "head": "1122176db6375e3000db015495fec05377f5e792", "first_commit": "1122176db6375e3000db015495fec05377f5e792"},
            "ricardoakinaga-dev/skills": {"fork": True, "parent": "n8n-io/skills", "license": "Apache-2.0", "head": "046c330c9308bbfc54ceab1adbe3d8fc6bebc8fa"},
            "ricardoakinaga-dev/andrej-karpathy-skills": {"fork": True, "parent": "multica-ai/andrej-karpathy-skills", "license": None, "head": "2c606141…", "head_exactness": "abbreviated observation; verify before reuse"},
            "ricardoakinaga-dev/antigravity-awesome-skills": {"fork": True, "parent": "sickn33/agentic-awesome-skills", "license": "MIT", "head": "07da49560037490a199d304e9f3a5c6ae1862f57"},
        },
    }
    (EVIDENCE / "normalized-query-ledger.json").write_text(json.dumps(ledger, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    manifest = {"schema_version": "1.0", "observed_at": datetime.now(timezone.utc).isoformat(), "runtime": "python urllib read-only", "api": api, "skills": skills, "raw_content_note": "A 404 is preserved as .error and means path not found at the checked ref; an API 403 is preserved as the rate-limit body. No remote repository was written.", "source_immutability": "No source repository or installed Skill was modified by this collector."}
    (EVIDENCE / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (EVIDENCE / "README.md").write_text("""# Frozen Provenance Evidence

This directory is a read-only evidence bundle captured by
`scripts/collect_provenance_evidence.py`. It contains:

- `manifest.json`: local/source hashes, raw-content URLs, HTTP statuses, line
  counts, and reproducible diff statistics;
- `raw/`: raw current fork/upstream/custom Skill responses or preserved 404/error
  bodies;
- `api/`: raw GitHub API responses or the preserved rate-limit response;
- `normalized-query-ledger.json`: normalized facts from successful earlier
  read-only queries, explicitly not presented as raw payloads.

Re-run the collector to refresh the snapshot only when a new audit observation
is intended. It never writes to GitHub or changes installed/source Skills.
""", encoding="utf-8")
    print(json.dumps({"evidence": str(EVIDENCE), "skills": len(skills), "api_endpoints": len(api)}, indent=2))


if __name__ == "__main__":
    main()
