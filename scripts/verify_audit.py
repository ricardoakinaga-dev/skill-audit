#!/usr/bin/env python3
"""Verify generated audit artifacts and source immutability."""

from __future__ import annotations

import csv
import difflib
import hashlib
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


REQUIRED_REPORTS = [
    "00-executive-summary.md", "01-skill-inventory.md", "02-functional-classification.md",
    "02b-skill-provenance.md", "03-static-audit.md", "04-overlap-analysis.md",
    "05-dependency-graph.md", "06-benchmark-methodology.md", "07-benchmark-results.md",
    "08-capability-gain.md", "09-skill-value-index.md", "10-native-redundancy.md",
    "11-context-pollution.md", "12-instruction-collisions.md", "13-authority-model.md",
    "14-custom-skills-audit.md", "15-capability-gaps.md", "16-capability-stack-v2.md",
    "17-skill-verdicts.md", "18-priority-roadmap.md", "19-contracts.md",
    "20-eval-strategy.md", "99-final-audit.md",
]
REQUIRED_DATA = [
    "skills-inventory.json", "skill-scores.json", "skill-overlap-matrix.csv",
    "benchmark-results.json", "capability-graph.json", "skill-lineage.json",
]
REQUIRED_DIAGRAMS = ["current-stack.mmd", "dependency-graph.mmd", "capability-stack-v2.mmd", "execution-flow.mmd", "skill-lineage.mmd"]


def fail(message: str, errors: list[str]) -> None:
    errors.append(message)


def main() -> int:
    errors: list[str] = []
    reports = ROOT / "reports"
    data = ROOT / "data"
    diagrams = ROOT / "diagrams"
    for name in REQUIRED_REPORTS:
        path = reports / name
        if not path.is_file() or path.stat().st_size == 0:
            fail(f"missing/empty report: {path}", errors)
    parsed: dict[str, object] = {}
    for name in REQUIRED_DATA:
        path = data / name
        if not path.is_file() or path.stat().st_size == 0:
            fail(f"missing/empty data file: {path}", errors)
        elif path.suffix == ".json":
            try:
                parsed[name] = json.loads(path.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                fail(f"invalid JSON {path}: {exc}", errors)
    for name in REQUIRED_DIAGRAMS:
        path = diagrams / name
        if not path.is_file() or "flowchart" not in path.read_text(encoding="utf-8"):
            fail(f"missing/invalid Mermaid diagram: {path}", errors)

    inventory = parsed.get("skills-inventory.json")
    scores = parsed.get("skill-scores.json")
    benchmark = parsed.get("benchmark-results.json")
    if isinstance(inventory, dict):
        skill_records = inventory.get("skills", [])
        if len(skill_records) != 41:
            fail(f"inventory path count expected 41, got {len(skill_records)}", errors)
        stored_hashes = {record["installed_path"]: record["sha256"] for record in skill_records}
        for path_text, expected in stored_hashes.items():
            path = Path(path_text)
            if not path.is_file():
                fail(f"original Skill path disappeared: {path}", errors)
                continue
            actual = hashlib.sha256(path.read_bytes()).hexdigest()
            if actual != expected:
                fail(f"original Skill changed after snapshot: {path}", errors)
    if isinstance(scores, dict) and len(scores.get("skills", [])) != 40:
        fail("skill-scores must contain 40 unique declared names", errors)
    matrix_path = data / "skill-overlap-matrix.csv"
    if matrix_path.is_file():
        with matrix_path.open(newline="", encoding="utf-8") as handle:
            rows = list(csv.reader(handle))
        if len(rows) != 41 or len(rows[0]) != 41 or any(len(row) != 41 for row in rows):
            fail(f"overlap matrix expected 40x40 plus headers, got {len(rows)} rows", errors)
    if isinstance(benchmark, dict) and len(benchmark.get("cases", [])) != 5:
        fail("benchmark must contain five fixed cases", errors)

    executable_root = data / "executable-evidence" / "engineering-framework"
    executable_manifest_path = executable_root / "manifest.json"
    if not executable_manifest_path.is_file():
        fail("missing frozen executable evidence manifest", errors)
    else:
        try:
            executable_manifest = json.loads(executable_manifest_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            fail(f"invalid executable evidence manifest: {exc}", errors)
            executable_manifest = {}
        expected_checks = {"doctor-agents", "doctor-codex", "evals-agents", "unit-tests-agents"}
        actual_checks = {item.get("key") for item in executable_manifest.get("checks", [])}
        if actual_checks != expected_checks:
            fail(f"executable evidence check set mismatch: {sorted(actual_checks)}", errors)
        for item in executable_manifest.get("checks", []):
            stdout_path = ROOT / item.get("stdout_path", "")
            stderr_path = ROOT / item.get("stderr_path", "")
            if not stdout_path.is_file() or not stderr_path.is_file():
                fail(f"missing executable evidence logs for {item.get('key')}", errors)
                continue
            stdout = stdout_path.read_text(encoding="utf-8")
            stderr = stderr_path.read_text(encoding="utf-8")
            if hashlib.sha256(stdout.encode()).hexdigest() != item.get("stdout_sha256"):
                fail(f"stdout evidence hash mismatch for {item.get('key')}", errors)
            if hashlib.sha256(stderr.encode()).hexdigest() != item.get("stderr_sha256"):
                fail(f"stderr evidence hash mismatch for {item.get('key')}", errors)
            if item.get("exit_status") != 0:
                fail(f"frozen executable check failed: {item.get('key')}", errors)
        for key, package in {"agents": Path("/home/ricardo/.agents/skills/engineering-framework/SKILL.md"), "codex": Path("/home/ricardo/.codex/skills/engineering-framework/SKILL.md")}.items():
            expected = executable_manifest.get("source_skill_hashes", {}).get(key, {}).get("sha256")
            if expected and hashlib.sha256(package.read_bytes()).hexdigest() != expected:
                fail(f"executable evidence source hash changed: {package}", errors)
        logs = {item.get("key"): (ROOT / item.get("stdout_path", "")).read_text(encoding="utf-8") + (ROOT / item.get("stderr_path", "")).read_text(encoding="utf-8") for item in executable_manifest.get("checks", []) if (ROOT / item.get("stdout_path", "")).is_file() and (ROOT / item.get("stderr_path", "")).is_file()}
        if "RESULT WARN (pass=42 warn=1 fail=0)" not in logs.get("doctor-agents", "") or "RESULT WARN (pass=42 warn=1 fail=0)" not in logs.get("doctor-codex", ""):
            fail("doctor evidence summary does not match recorded 42/1/0 result", errors)
        if "RESULT WARN (pass=6 warn=1 fail=0)" not in logs.get("evals-agents", ""):
            fail("eval evidence summary does not match recorded 6/1/0 result", errors)
        if "Ran 216 tests" not in logs.get("unit-tests-agents", "") or "OK" not in logs.get("unit-tests-agents", ""):
            fail("unit test evidence summary does not contain 216 tests / OK", errors)

    # Provenance evidence is checked as a frozen bundle. Remote HTTP failures
    # are warnings/known limitations; successful raw responses are fully
    # rehashed and their drift stats are recomputed against installed files.
    evidence_root = data / "provenance-evidence"
    evidence_manifest_path = evidence_root / "manifest.json"
    warnings: list[str] = []
    evidence_manifest = None
    if not evidence_manifest_path.is_file():
        fail("missing provenance evidence manifest", errors)
    else:
        try:
            evidence_manifest = json.loads(evidence_manifest_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            fail(f"invalid provenance evidence manifest: {exc}", errors)
    if isinstance(evidence_manifest, dict):
        for endpoint, item in evidence_manifest.get("api", {}).items():
            raw_path = ROOT / item.get("path", "")
            if not raw_path.is_file():
                fail(f"missing raw provenance API capture: {raw_path}", errors)
            elif hashlib.sha256(raw_path.read_bytes()).hexdigest() != item.get("sha256"):
                fail(f"raw provenance API capture hash mismatch: {raw_path}", errors)
            if item.get("http_status") != 200:
                warnings.append(f"provenance API endpoint {endpoint} was not replayable ({item.get('http_status')})")
        lineage_by_name = {}
        lineage_path = data / "skill-lineage.json"
        if lineage_path.is_file():
            lineage_by_name = {item["skill"]: item for item in json.loads(lineage_path.read_text(encoding="utf-8")).get("skills", [])}
        for item in evidence_manifest.get("skills", []):
            name = item["skill"]
            for local in item.get("installed", []):
                path = Path(local["path"])
                if local.get("status") == "VERIFIED" and hashlib.sha256(path.read_bytes()).hexdigest() != local.get("sha256"):
                    fail(f"provenance installed hash mismatch: {path}", errors)
            source = item.get("local_source_snapshot")
            if source and source.get("status") == "VERIFIED":
                source_path = Path(source["path"])
                if hashlib.sha256(source_path.read_bytes()).hexdigest() != source.get("sha256"):
                    fail(f"provenance source-snapshot hash mismatch: {source_path}", errors)
                if source.get("hash_equal_to_installed") is not True:
                    fail(f"installed/source snapshot are not equal for {name}", errors)
            remote_map = item.get("remote", {})
            upstream = remote_map.get("upstream_current")
            if upstream and upstream.get("http_status") == 200:
                raw_path = ROOT / upstream["path"]
                if not raw_path.is_file() or hashlib.sha256(raw_path.read_bytes()).hexdigest() != upstream.get("sha256"):
                    fail(f"upstream raw evidence invalid for {name}", errors)
                installed_path = Path(item["installed"][0]["path"])
                old = installed_path.read_text(encoding="utf-8", errors="replace").splitlines()
                new = raw_path.read_text(encoding="utf-8", errors="replace").splitlines()
                diff = list(difflib.unified_diff(old, new, n=0))
                changed = sum(1 for line in diff if line.startswith(("+", "-")) and not line.startswith(("+++", "---")))
                if changed != upstream.get("diff_changed_lines_vs_installed"):
                    fail(f"upstream drift stat not reproducible for {name}: {changed} != {upstream.get('diff_changed_lines_vs_installed')}", errors)
                lineage = lineage_by_name.get(name, {})
                if isinstance(lineage.get("upstream_diff_lines_observed"), int) and changed != lineage["upstream_diff_lines_observed"]:
                    fail(f"lineage upstream drift mismatch for {name}: {changed} != {lineage['upstream_diff_lines_observed']}", errors)
            elif upstream:
                warnings.append(f"upstream raw content unavailable for {name} ({upstream.get('http_status')})")
            for label, remote in remote_map.items():
                if remote.get("http_status") == 200:
                    raw_path = ROOT / remote["path"]
                    if not raw_path.is_file() or hashlib.sha256(raw_path.read_bytes()).hexdigest() != remote.get("sha256"):
                        fail(f"raw provenance content invalid for {name}/{label}", errors)

        ledger_path = evidence_root / "normalized-query-ledger.json"
        if not ledger_path.is_file():
            fail("missing normalized provenance query ledger", errors)
        else:
            ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
            if "not a replacement for raw API payloads" not in ledger.get("note", ""):
                fail("normalized provenance ledger does not disclose non-raw status", errors)

    for report_name in ["09-skill-value-index.md", "17-skill-verdicts.md"]:
        text = (reports / report_name).read_text(encoding="utf-8") if (reports / report_name).exists() else ""
        if "| Skill | Type | Score | Capability Gain | Token Cost | Overlap | Verdict | Priority |" not in text:
            fail(f"mandatory consolidated table absent from {report_name}", errors)
        if report_name == "17-skill-verdicts.md" and "| Skill | Keep? | Why | Replace With / Merge Into |" not in text:
            fail("mandatory keep/merge table absent from reports/17-skill-verdicts.md", errors)

    experiment_dirs = sorted(path.name for path in (ROOT / "experiments").glob("*-vNext") if path.is_dir())
    if experiment_dirs != ["engineering-framework-vNext", "tdd-workflow-vNext", "verification-loop-vNext"]:
        fail(f"expected exactly three vNext experiment dirs, got {experiment_dirs}", errors)
    scenarios = ROOT / "evals/skill-routing/scenarios.json"
    if not scenarios.is_file() or len(json.loads(scenarios.read_text(encoding="utf-8")).get("scenarios", [])) != 5:
        fail("routing eval fixture missing or not five scenarios", errors)

    secret_like = re.compile(r"(?:sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|Bearer\s+[A-Za-z0-9._-]{20,})")
    for path in ROOT.rglob("*"):
        if path.is_file() and ".git" not in path.parts:
            matches = [match.group(0) for match in secret_like.finditer(path.read_text(encoding="utf-8", errors="ignore"))]
            real_like = [match for match in matches if "..." not in match and not match.endswith("<REDACTED>")]
            if real_like:
                fail(f"secret-like token pattern found in audit artifact: {path}", errors)

    if errors:
        print("AUDIT_VERIFY_FAIL")
        print("\n".join(f"- {error}" for error in errors))
        return 1
    print("AUDIT_VERIFY_PASS")
    print(f"reports={len(REQUIRED_REPORTS)} data={len(REQUIRED_DATA)} diagrams={len(REQUIRED_DIAGRAMS)} original_skill_hashes=41 experiments=3 eval_cases=5 executable_checks=4")
    if warnings:
        print("WARNINGS")
        print("\n".join(f"- {warning}" for warning in warnings))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
