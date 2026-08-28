#!/usr/bin/env python3
"""Collect a read-only forensic snapshot of the Codex skill surfaces.

This script intentionally treats filesystem paths as evidence and does not
modify any source skill. Generated JSON is audit data, not a source of truth
for runtime behavior.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


WORKSPACE = Path(__file__).resolve().parents[1]
CODEX_ROOT = Path("/home/ricardo/.codex")
SYSTEM_ROOT = CODEX_ROOT / "skills" / ".system"
CODEX_SKILLS_ROOT = CODEX_ROOT / "skills"
AGENTS_SKILLS_ROOT = Path("/home/ricardo/.agents/skills")
CLAUDE_ROOTS = [
    Path("/home/ricardo/.claude/.agents/skills"),
    Path("/home/ricardo/.claude/skills"),
]


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def command_output(args: list[str]) -> dict[str, Any]:
    try:
        proc = subprocess.run(args, check=False, capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"status": "UNKNOWN", "error": type(exc).__name__}
    return {
        "status": "VERIFIED" if proc.returncode == 0 else "FAILED",
        "exit_status": proc.returncode,
        "stdout": proc.stdout.strip(),
        "stderr": proc.stderr.strip(),
    }


def parse_frontmatter(text: str) -> dict[str, Any]:
    if not text.startswith("---"):
        return {"present": False}
    parts = text.split("---", 2)
    if len(parts) != 3:
        return {"present": False, "malformed": True}
    values: dict[str, Any] = {"present": True}
    for raw_line in parts[1].splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, value = line.split(":", 1)
        value = value.strip()
        if (value.startswith('"') and value.endswith('"')) or (
            value.startswith("'") and value.endswith("'")
        ):
            value = value[1:-1]
        values[key.strip()] = value
    return values


def direct_skill_files(root: Path) -> list[Path]:
    if not root.exists():
        return []
    return sorted(root.glob("*/SKILL.md"))


def all_files(directory: Path) -> list[Path]:
    if not directory.exists():
        return []
    return [p for p in directory.rglob("*") if p.is_file() and ".git" not in p.parts]


def instruction_signals(text: str) -> dict[str, int]:
    lower = text.lower()
    return {
        "headings": len(re.findall(r"^#{1,6}\s+", text, re.MULTILINE)),
        "code_fences": text.count("```") // 2,
        "absolute_terms": len(
            re.findall(r"\b(?:must|never|always|required|mandatory|do not|only|stop)\b", lower)
        ),
        "when_to_activate_terms": len(re.findall(r"\bwhen to (?:use|activate)\b", lower)),
        "runtime_specific_terms": len(
            re.findall(r"\b(?:claude code|cursor|opencode|codex|mcp|playwright|tmux|subagent)\b", lower)
        ),
        "tool_reference_terms": len(
            re.findall(r"\b(?:tool|browser|web search|github|context7|exa|firecrawl|image_gen)\b", lower)
        ),
        "loop_terms": len(re.findall(r"\b(?:loop|retry|iteration|rework|gauntlet|verification)\b", lower)),
    }


def openai_metadata(skill_dir: Path) -> dict[str, Any]:
    metadata_path = skill_dir / "agents" / "openai.yaml"
    if not metadata_path.exists():
        return {"present": False}
    text = metadata_path.read_text(errors="replace")
    implicit = re.search(r"^\s*allow_implicit_invocation:\s*(true|false)\s*$", text, re.MULTILINE)
    display = re.search(r"^\s*display_name:\s*[\"']?([^\"'\n]+)", text, re.MULTILINE)
    short = re.search(r"^\s*short_description:\s*[\"']?([^\"'\n]+)", text, re.MULTILINE)
    return {
        "present": True,
        "path": str(metadata_path),
        "bytes": metadata_path.stat().st_size,
        "lines": len(text.splitlines()),
        "sha256": sha256_bytes(metadata_path.read_bytes()),
        "allow_implicit_invocation": (implicit.group(1) == "true") if implicit else None,
        "display_name": display.group(1).strip() if display else None,
        "short_description": short.group(1).strip() if short else None,
        "has_dependencies_section": bool(re.search(r"^dependencies:\s*$", text, re.MULTILINE)),
    }


def skill_record(path: Path, root_kind: str) -> dict[str, Any]:
    raw = path.read_bytes()
    text = raw.decode("utf-8", errors="replace")
    skill_dir = path.parent
    files = all_files(skill_dir)
    children = sorted({p.name for p in skill_dir.iterdir() if p.is_dir()})
    extension_counts: dict[str, int] = defaultdict(int)
    for file in files:
        extension_counts[file.suffix.lower() or "[no-extension]"] += 1
    stat = path.stat()
    frontmatter = parse_frontmatter(text)
    return {
        "skill_directory_name": skill_dir.name,
        "installed_path": str(path),
        "root_kind": root_kind,
        "frontmatter": frontmatter,
        "name": frontmatter.get("name", skill_dir.name),
        "description": frontmatter.get("description", ""),
        "openai_metadata": openai_metadata(skill_dir),
        "bytes": len(raw),
        "lines": len(text.splitlines()),
        "words": len(text.split()),
        "sha256": sha256_bytes(raw),
        "mtime": datetime.fromtimestamp(stat.st_mtime, timezone.utc).isoformat(),
        "mode": oct(stat.st_mode & 0o777),
        "child_directories": children,
        "file_count_recursive": len(files),
        "total_bytes_recursive": sum(p.stat().st_size for p in files),
        "extension_counts": dict(sorted(extension_counts.items())),
        "references": sorted(set(re.findall(r"(?:\.\./|references/|scripts/|assets/|tests/)[^\s)`]*", text))),
        "signals": instruction_signals(text),
    }


def root_record(root: Path, kind: str) -> dict[str, Any]:
    files = all_files(root)
    return {
        "path": str(root),
        "kind": kind,
        "exists": root.exists(),
        "direct_skill_directories": [p.parent.name for p in direct_skill_files(root)],
        "file_count_recursive": len(files),
        "total_bytes_recursive": sum(p.stat().st_size for p in files),
    }


def git_record(path: Path) -> dict[str, Any]:
    root = command_output(["git", "-C", str(path), "rev-parse", "--show-toplevel"])
    if root.get("status") != "VERIFIED":
        return {"path": str(path), "status": "NO_GIT_REPOSITORY"}
    result: dict[str, Any] = {"path": str(path), "status": "VERIFIED", "root": root.get("stdout")}
    for key, args in {
        "status": ["git", "-C", str(path), "status", "--short", "--branch"],
        "remotes": ["git", "-C", str(path), "remote", "-v"],
        "head": ["git", "-C", str(path), "log", "-1", "--format=%H%n%aI%n%an%n%s"],
        "first_commit": ["git", "-C", str(path), "log", "--reverse", "-1", "--format=%H%n%aI%n%an%n%s"],
    }.items():
        command = command_output(args)
        result[key] = {k: v for k, v in command.items() if k != "stderr" or v}
    return result


def safe_config_inventory(config_path: Path) -> dict[str, Any]:
    if not config_path.exists():
        return {"path": str(config_path), "status": "UNKNOWN", "reason": "missing"}
    sections: list[str] = []
    keys_by_section: dict[str, list[str]] = defaultdict(list)
    current = "[root]"
    for raw_line in config_path.read_text(errors="replace").splitlines():
        line = raw_line.strip()
        if line.startswith("[") and line.endswith("]"):
            current = line
            sections.append(line)
            continue
        match = re.match(r"([A-Za-z0-9_.-]+)\s*=", line)
        if match:
            keys_by_section[current].append(match.group(1))
    return {
        "path": str(config_path),
        "status": "VERIFIED",
        "sections": sections,
        "keys_by_section": {key: sorted(values) for key, values in keys_by_section.items()},
        "raw_values_intentionally_omitted": True,
    }


def main() -> None:
    observed_at = datetime.now(timezone.utc).isoformat()
    codex_version = command_output(["codex", "--version"])
    root_specs = [
        (SYSTEM_ROOT, "codex-system"),
        (CODEX_SKILLS_ROOT, "codex-user-root"),
        (AGENTS_SKILLS_ROOT, "agents-user-root"),
    ]
    skills: list[dict[str, Any]] = []
    for root, kind in root_specs:
        for path in direct_skill_files(root):
            skills.append(skill_record(path, kind))
    # The system root has one additional directory marker and is intentionally
    # not treated as a Skill. Direct child SKILL.md files are the discovery unit.
    by_hash: dict[str, list[str]] = defaultdict(list)
    by_name: dict[str, list[str]] = defaultdict(list)
    for record in skills:
        by_hash[record["sha256"]].append(record["installed_path"])
        by_name[record["name"]].append(record["installed_path"])

    known_source_paths = [
        Path("/home/ricardo/everything-claude-code-codex-install"),
        Path("/home/ricardo/cvg-master-rag-v2"),
        Path("/home/ricardo/deepseek-harness"),
    ]
    snapshot = {
        "schema_version": "1.0",
        "observed_at": observed_at,
        "workspace": str(WORKSPACE),
        "scope": {
            "primary": [str(SYSTEM_ROOT), str(CODEX_SKILLS_ROOT), str(AGENTS_SKILLS_ROOT)],
            "comparison_only": [str(p) for p in CLAUDE_ROOTS],
            "discovery_unit": "direct child directory containing SKILL.md",
            "source_files_unchanged": True,
        },
        "runtime": {
            "codex_version": codex_version,
            "config": safe_config_inventory(CODEX_ROOT / "config.toml"),
        },
        "roots": [root_record(root, kind) for root, kind in root_specs],
        "skills": sorted(skills, key=lambda item: item["installed_path"]),
        "duplicate_groups": {
            "identical_content": [paths for paths in by_hash.values() if len(paths) > 1],
            "same_declared_name": [paths for paths in by_name.values() if len(paths) > 1],
        },
        "comparison_roots": [root_record(root, "comparison-only") for root in CLAUDE_ROOTS],
        "known_local_source_repositories": [git_record(path) for path in known_source_paths if path.exists()],
        "limitations": [
            "Filesystem inventory cannot prove which Skill was selected for a particular prompt.",
            "Config values are intentionally omitted; section/key presence is not runtime execution evidence.",
            "GitHub provenance is collected separately because many installed directories are not Git repositories.",
        ],
    }
    destination = WORKSPACE / "data" / "skills-inventory.json"
    destination.write_text(json.dumps(snapshot, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({
        "destination": str(destination),
        "skill_paths": len(skills),
        "unique_declared_names": len(by_name),
        "identical_groups": len([v for v in by_hash.values() if len(v) > 1]),
        "observed_at": observed_at,
    }, indent=2))


if __name__ == "__main__":
    main()
