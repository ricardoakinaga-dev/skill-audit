#!/usr/bin/env python3
"""Capture raw deterministic check outputs for the custom framework package."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "data" / "executable-evidence" / "engineering-framework"
PACKAGES = {
    "agents": Path("/home/ricardo/.agents/skills/engineering-framework"),
    "codex": Path("/home/ricardo/.codex/skills/engineering-framework"),
}


def digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8", errors="replace")).hexdigest()


def run_check(key: str, command: list[str], cwd: Path, env: dict[str, str]) -> dict:
    completed = subprocess.run(command, cwd=cwd, env=env, text=True, capture_output=True, check=False, timeout=180)
    stdout_path = DEST / f"{key}.stdout.txt"
    stderr_path = DEST / f"{key}.stderr.txt"
    stdout_path.write_text(completed.stdout, encoding="utf-8")
    stderr_path.write_text(completed.stderr, encoding="utf-8")
    return {
        "key": key,
        "command": " ".join(command),
        "cwd": str(cwd),
        "exit_status": completed.returncode,
        "stdout_path": str(stdout_path.relative_to(ROOT)),
        "stderr_path": str(stderr_path.relative_to(ROOT)),
        "stdout_sha256": digest(completed.stdout),
        "stderr_sha256": digest(completed.stderr),
        "stdout_bytes": len(completed.stdout.encode()),
        "stderr_bytes": len(completed.stderr.encode()),
        "captured_at": datetime.now(timezone.utc).isoformat(),
    }


def main() -> None:
    DEST.mkdir(parents=True, exist_ok=True)
    environment = dict(os.environ)
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    records = []
    records.append(run_check("doctor-agents", ["python3", str(PACKAGES["agents"] / "scripts/doctor.py"), "--root", str(PACKAGES["agents"])], ROOT, environment))
    records.append(run_check("doctor-codex", ["python3", str(PACKAGES["codex"] / "scripts/doctor.py"), "--root", str(PACKAGES["codex"])], ROOT, environment))
    records.append(run_check("evals-agents", ["python3", "scripts/run_evals.py"], PACKAGES["agents"], environment))
    records.append(run_check("unit-tests-agents", ["python3", "-m", "unittest", "discover", "-s", "tests", "-v"], PACKAGES["agents"], environment))
    package_hashes = {}
    for key, package in PACKAGES.items():
        skill = package / "SKILL.md"
        package_hashes[key] = {"path": str(skill), "sha256": hashlib.sha256(skill.read_bytes()).hexdigest(), "bytes": skill.stat().st_size}
    manifest = {
        "schema_version": "1.0",
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "purpose": "Freeze executable evidence cited by the audit; this is package evidence, not universal model-quality evidence.",
        "environment": {"codex_version": "codex-cli 0.150.1", "python": os.sys.version.split()[0], "bytecode_disabled": True},
        "source_skill_hashes": package_hashes,
        "checks": records,
        "interpretation": {
            "doctor": "deterministic package contract/health output",
            "evals": "static contract eval output; WARN means forward model eval was not run",
            "unit_tests": "package test suite output",
            "not_proven": "These checks do not prove that a model follows the Skill or that the Skill improves every task.",
        },
    }
    (DEST / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"destination": str(DEST), "checks": len(records), "all_exit_zero": all(item["exit_status"] == 0 for item in records)}, indent=2))


if __name__ == "__main__":
    main()
