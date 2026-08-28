#!/usr/bin/env python3
"""Build the forensic skill-audit artifacts from the frozen local snapshot.

This generator only writes inside the audit workspace. It never edits a
source Skill, a source repository, Codex configuration, or an installed
runtime. Numeric scores are coarse prioritization indices, not claims of
causal quality unless a separate evidence field says so.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
INVENTORY_PATH = ROOT / "data" / "skills-inventory.json"
OBSERVED_AT = "2026-08-28"
CODEX_VERSION = "codex-cli 0.150.1"
OPENAI_SKILLS_DOCS = "https://learn.chatgpt.com/docs/build-skills"
ECC_FORK_URL = "https://github.com/ricardoakinaga-dev/everything-claude-code"
ECC_UPSTREAM_URL = "https://github.com/affaan-m/ECC"


def load_inventory() -> dict[str, Any]:
    return json.loads(INVENTORY_PATH.read_text(encoding="utf-8"))


def canonical_records(inventory: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Prefer a visible/user record, then the system record, per name."""
    rank = {"agents-user-root": 0, "codex-user-root": 1, "codex-system": 2}
    result: dict[str, dict[str, Any]] = {}
    for record in sorted(inventory["skills"], key=lambda r: (rank.get(r["root_kind"], 9), r["installed_path"])):
        result.setdefault(record["name"], record)
    return result


# Coarse, evidence-backed decision index. Score anchors:
# 90-100 systemic/high-value with direct or strong executable evidence;
# 75-89 high-value specialist/control capability;
# 55-74 useful but conditional, overlapping, or portability-limited;
# <55 narrow/legacy/mostly redundant. This is a prioritization aid, not a
# benchmark result. Capability gain is a 1..5 ordinal anchored in the report.
SCORES: dict[str, dict[str, Any]] = {
    "api-design": {"type": "engineering/api", "score": 85, "gain": 4, "priority": "P1", "verdict": "KEEP", "keep": "YES", "cluster": "API/backend/security", "overlap": 0.18, "confidence": "MEDIUM", "activation": "GOOD-NARROW", "note": "Clear HTTP-contract scope; overlaps backend on API examples, but the contract boundary is distinct."},
    "article-writing": {"type": "creative/content", "score": 66, "gain": 3, "priority": "P2", "verdict": "KEEP-CONDITIONAL", "keep": "YES", "cluster": "content/crosspost", "overlap": 0.10, "confidence": "MEDIUM", "activation": "GOOD", "note": "Useful for long-form voice and structure; keep separate from platform distribution."},
    "backend-patterns": {"type": "engineering/backend", "score": 86, "gain": 5, "priority": "P1", "verdict": "KEEP", "keep": "YES", "cluster": "API/backend/security", "overlap": 0.24, "confidence": "MEDIUM", "activation": "GOOD-NARROW", "note": "High practical value for server/data boundaries; overlap with api-design/security is complementary, not equivalence."},
    "bun-runtime": {"type": "engineering/runtime", "score": 60, "gain": 2, "priority": "P2", "verdict": "KEEP-CONDITIONAL", "keep": "YES", "cluster": "frontend/runtime/docs", "overlap": 0.09, "confidence": "LOW", "activation": "NARROW", "note": "Specific runtime guidance; only load when Bun or package-manager/runtime migration is in scope."},
    "claude-api": {"type": "integration/provider", "score": 58, "gain": 3, "priority": "P2", "verdict": "KEEP-EXPLICIT", "keep": "YES", "cluster": "provider integrations", "overlap": 0.04, "confidence": "LOW", "activation": "NARROW", "note": "Useful for Anthropic API work, but portability and provider-specific assumptions limit implicit activation."},
    "coding-standards": {"type": "quality/standards", "score": 68, "gain": 3, "priority": "P1", "verdict": "KEEP-NARROW", "keep": "YES", "cluster": "quality conventions", "overlap": 0.22, "confidence": "MEDIUM", "activation": "TOO-BROAD", "note": "Helpful baseline, but immutability and review language duplicates project rules and specialist skills."},
    "content-engine": {"type": "creative/content", "score": 75, "gain": 4, "priority": "P2", "verdict": "KEEP", "keep": "YES", "cluster": "content/crosspost", "overlap": 0.33, "confidence": "MEDIUM", "activation": "BROAD", "note": "Strong source-content system; crosspost should consume it rather than duplicate it."},
    "crosspost": {"type": "creative/distribution", "score": 74, "gain": 3, "priority": "P2", "verdict": "KEEP-SEPARATE", "keep": "YES", "cluster": "content/crosspost", "overlap": 0.30, "confidence": "MEDIUM", "activation": "GOOD", "note": "Distribution constraints are distinct from content ideation; explicit dependency on content-engine is valuable."},
    "deep-research": {"type": "research/synthesis", "score": 82, "gain": 4, "priority": "P1", "verdict": "KEEP-LAYERED", "keep": "YES", "cluster": "research", "overlap": 0.17, "confidence": "MEDIUM", "activation": "BROAD", "note": "Synthesis and evidence protocol; should select a search provider rather than compete with Exa/native web."},
    "dmux-workflows": {"type": "control/cross-harness", "score": 50, "gain": 2, "priority": "P2", "verdict": "DEMOTE-CROSS-HARNESS", "keep": "CONDITIONAL", "cluster": "control plane", "overlap": 0.08, "confidence": "MEDIUM", "activation": "NARROW", "note": "tmux and external-harness workflow; native multi-agent capability reduces default need."},
    "documentation-lookup": {"type": "research/documentation", "score": 80, "gain": 4, "priority": "P1", "verdict": "KEEP", "keep": "YES", "cluster": "research", "overlap": 0.16, "confidence": "MEDIUM", "activation": "GOOD", "note": "Provider-selection and current-docs guidance; Context7 is the direct dependency."},
    "e2e-testing": {"type": "quality/e2e", "score": 82, "gain": 4, "priority": "P1", "verdict": "KEEP", "keep": "YES", "cluster": "quality", "overlap": 0.20, "confidence": "MEDIUM", "activation": "GOOD", "note": "Concrete Playwright patterns; must be selected by user-flow scope, not every code change."},
    "engineering-framework": {"type": "control/director", "score": 90, "gain": 5, "priority": "P0", "verdict": "KEEP-CANONICAL", "keep": "YES-ONE-CANONICAL", "cluster": "control plane", "overlap": 0.30, "confidence": "HIGH", "activation": "GOOD-WITH-SCALE", "note": "Highest systemic value and deterministic package evidence; one canonical installation is required."},
    "elevenlabs-api": {"type": "integration/audio-provider", "score": 63, "gain": 3, "priority": "P2", "verdict": "KEEP-EXPLICIT", "keep": "YES", "cluster": "media", "overlap": 0.10, "confidence": "LOW", "activation": "NARROW", "note": "Useful backend-safe ElevenLabs integration guidance; provider/key prerequisites make implicit activation inappropriate."},
    "eval-harness": {"type": "assurance/evals", "score": 73, "gain": 4, "priority": "P1", "verdict": "KEEP-CONDITIONAL", "keep": "YES", "cluster": "assurance", "overlap": 0.16, "confidence": "MEDIUM", "activation": "NARROW", "note": "Valuable regression discipline, but current instructions target Claude Code paths and need Codex contracts."},
    "everything-claude-code-conventions": {"type": "quality/legacy-conventions", "score": 42, "gain": 2, "priority": "P3", "verdict": "DEMOTE-SCOPE", "keep": "CONDITIONAL", "cluster": "quality conventions", "overlap": 0.15, "confidence": "MEDIUM", "activation": "TOO-BROAD", "note": "Repo-specific ECC conventions are not a universal quality layer; activate only inside that project."},
    "exa-search": {"type": "research/provider", "score": 76, "gain": 4, "priority": "P1", "verdict": "KEEP-CONDITIONAL", "keep": "YES", "cluster": "research", "overlap": 0.22, "confidence": "MEDIUM", "activation": "GOOD-BUT-TOOL-DRIFT", "note": "Useful provider specialization; installed instructions mention tool modes that differ from the observed MCP surface and current upstream."},
    "fal-ai-media": {"type": "creative/media/provider", "score": 66, "gain": 3, "priority": "P2", "verdict": "KEEP-CONDITIONAL", "keep": "YES", "cluster": "media", "overlap": 0.21, "confidence": "LOW", "activation": "NARROW", "note": "High value only when fal.ai is authorized and available; MCP/API prerequisites must be explicit."},
    "frontend-patterns": {"type": "engineering/frontend", "score": 84, "gain": 5, "priority": "P1", "verdict": "KEEP", "keep": "YES", "cluster": "frontend/runtime/docs", "overlap": 0.21, "confidence": "MEDIUM", "activation": "BROAD", "note": "High-value UI architecture guidance; large body and broad React/Next trigger require scope gating."},
    "frontend-slides": {"type": "creative/presentations", "score": 67, "gain": 3, "priority": "P2", "verdict": "KEEP-EXPLICIT", "keep": "YES", "cluster": "media", "overlap": 0.09, "confidence": "LOW", "activation": "GOOD", "note": "Distinct deliverable and workflow; activate only for HTML presentations or PPTX conversion."},
    "gauntlet-loop": {"type": "assurance/independent-critique", "score": 86, "gain": 5, "priority": "P0", "verdict": "KEEP-CONDITIONAL", "keep": "YES", "cluster": "assurance", "overlap": 0.31, "confidence": "MEDIUM", "activation": "LARGE-REVIEW-GATED", "note": "Strong independent-critique and stop protocol; should be reserved for high-bar review, not every change."},
    "graphic-creation": {"type": "creative/graphics", "score": 72, "gain": 4, "priority": "P2", "verdict": "KEEP-NARROW", "keep": "YES", "cluster": "media", "overlap": 0.18, "confidence": "MEDIUM", "activation": "TOO-BROAD", "note": "Useful visual-quality workflow; broad “any graphic” trigger can compete with imagegen and media providers."},
    "imagegen": {"type": "creative/media/system", "score": 80, "gain": 4, "priority": "P1", "verdict": "KEEP-SYSTEM", "keep": "YES", "cluster": "media", "overlap": 0.20, "confidence": "MEDIUM", "activation": "GOOD", "note": "System-native image generation/editing guidance; direct native tool overlap is intentional but should not cause duplicate workflows."},
    "investor-materials": {"type": "business/creative", "score": 66, "gain": 3, "priority": "P2", "verdict": "KEEP-CONDITIONAL", "keep": "YES", "cluster": "investor/content", "overlap": 0.12, "confidence": "LOW", "activation": "GOOD", "note": "Distinct artifacts and consistency constraints; keep separate from outreach."},
    "investor-outreach": {"type": "business/content", "score": 65, "gain": 3, "priority": "P2", "verdict": "KEEP-CONDITIONAL", "keep": "YES", "cluster": "investor/content", "overlap": 0.12, "confidence": "LOW", "activation": "GOOD", "note": "Message-level investor work; should compose with market research and materials instead of activating alone for lists."},
    "market-research": {"type": "research/business", "score": 72, "gain": 3, "priority": "P2", "verdict": "KEEP-LAYERED", "keep": "YES", "cluster": "research", "overlap": 0.16, "confidence": "MEDIUM", "activation": "GOOD", "note": "Decision-oriented synthesis distinct from provider search; source attribution is valuable."},
    "nextjs-turbopack": {"type": "engineering/runtime", "score": 70, "gain": 3, "priority": "P2", "verdict": "KEEP-CONDITIONAL", "keep": "YES", "cluster": "frontend/runtime/docs", "overlap": 0.18, "confidence": "MEDIUM", "activation": "VERSION-GATED", "note": "Useful current-version guidance; upstream adds the Next 16 proxy.ts distinction, so drift matters."},
    "openai-docs": {"type": "research/provider-docs/system", "score": 88, "gain": 4, "priority": "P1", "verdict": "KEEP-SYSTEM", "keep": "YES", "cluster": "system/control", "overlap": 0.11, "confidence": "MEDIUM", "activation": "GOOD", "note": "Authoritative product-docs routing; should be preferred for OpenAI product questions."},
    "orchestrate": {"type": "control/orchestration", "score": 82, "gain": 4, "priority": "P0", "verdict": "KEEP-BY-GATE", "keep": "YES", "cluster": "control plane", "overlap": 0.27, "confidence": "MEDIUM", "activation": "COMPLEXITY-GATED", "note": "Useful delegation/parallelism policy; cannot own requirements, architecture, or final quality verdict."},
    "plugin-creator": {"type": "control/integration", "score": 72, "gain": 3, "priority": "P2", "verdict": "KEEP-SYSTEM", "keep": "YES", "cluster": "system/control", "overlap": 0.14, "confidence": "MEDIUM", "activation": "EXPLICIT", "note": "Scoped plugin scaffolding capability; overlaps skill-creator only at packaging boundaries."},
    "review-agent": {"type": "quality/internal", "score": 78, "gain": 4, "priority": "P1", "verdict": "KEEP-INTERNAL", "keep": "YES-INTERNAL", "cluster": "assurance", "overlap": 0.11, "confidence": "LOW", "activation": "EXPLICIT-ONLY", "note": "System internal review surface; hidden from implicit routing by its metadata and should not be treated as a user-facing Skill."},
    "security-review": {"type": "quality/security", "score": 88, "gain": 5, "priority": "P0", "verdict": "KEEP", "keep": "YES", "cluster": "quality", "overlap": 0.23, "confidence": "MEDIUM", "activation": "BOUNDARY-GATED", "note": "High-risk boundary review is structurally valuable; do not activate for harmless copy edits."},
    "skill-creator": {"type": "control/skill-authoring", "score": 79, "gain": 4, "priority": "P1", "verdict": "KEEP-SYSTEM", "keep": "YES", "cluster": "system/control", "overlap": 0.14, "confidence": "MEDIUM", "activation": "EXPLICIT", "note": "Important for creating/updating Skills; distinct from plugin packaging and installation."},
    "skill-installer": {"type": "control/installation", "score": 70, "gain": 3, "priority": "P2", "verdict": "KEEP-SYSTEM", "keep": "YES", "cluster": "system/control", "overlap": 0.08, "confidence": "MEDIUM", "activation": "EXPLICIT", "note": "Scoped installation workflow; no reason for implicit activation during ordinary coding."},
    "strategic-compact": {"type": "control/context", "score": 58, "gain": 2, "priority": "P2", "verdict": "DEMOTE-EXPLICIT", "keep": "CONDITIONAL", "cluster": "control plane", "overlap": 0.11, "confidence": "MEDIUM", "activation": "TOO-BROAD", "note": "Useful milestone discipline, but its Claude hooks and native context management create redundancy/portability debt."},
    "tdd-workflow": {"type": "quality/testing", "score": 78, "gain": 4, "priority": "P1", "verdict": "KEEP-CONDITIONAL", "keep": "YES", "cluster": "quality", "overlap": 0.22, "confidence": "MEDIUM", "activation": "OVER-STRICT", "note": "Strong test-first discipline; current mandatory unit/integration/E2E language conflicts with proportional task routing."},
    "verification-loop": {"type": "quality/verification", "score": 84, "gain": 5, "priority": "P0", "verdict": "KEEP-CANONICAL-QUALITY", "keep": "YES", "cluster": "quality", "overlap": 0.17, "confidence": "MEDIUM", "activation": "GOOD-WITH-STOP-CONTRACT", "note": "Essential evidence gate; must report claims/evidence/gaps and defer iterative assurance to gauntlet."},
    "video-editing": {"type": "creative/media", "score": 68, "gain": 3, "priority": "P2", "verdict": "KEEP-EXPLICIT", "keep": "YES", "cluster": "media", "overlap": 0.20, "confidence": "LOW", "activation": "GOOD", "note": "Distinct real-footage pipeline; its toolchain dependencies should be checked before loading the full body."},
    "vps-truth-source": {"type": "operations/infrastructure", "score": 78, "gain": 4, "priority": "P1", "verdict": "KEEP-EXPLICIT", "keep": "YES", "cluster": "operations", "overlap": 0.00, "confidence": "MEDIUM", "activation": "EXPLICIT-ONLY", "note": "High local value for infrastructure truth, but machine-specific paths and memory assumptions make implicit use unsafe."},
    "x-api": {"type": "integration/social", "score": 68, "gain": 3, "priority": "P2", "verdict": "KEEP-CONDITIONAL", "keep": "YES", "cluster": "content/integrations", "overlap": 0.14, "confidence": "LOW", "activation": "GOOD-BUT-MISSING-DEPENDENCY", "note": "Useful X API integration guidance; references absent connections-optimizer and must degrade gracefully."},
}


ECC_SKILLS = {
    "api-design", "article-writing", "backend-patterns", "bun-runtime", "claude-api",
    "coding-standards", "content-engine", "crosspost", "deep-research",
    "dmux-workflows", "documentation-lookup", "e2e-testing", "eval-harness",
    "everything-claude-code-conventions", "exa-search", "fal-ai-media",
    "frontend-patterns", "frontend-slides", "investor-materials", "investor-outreach",
    "market-research", "nextjs-turbopack", "security-review", "strategic-compact",
    "tdd-workflow", "verification-loop", "video-editing", "x-api",
}


# Expected activation frequency is a planning estimate, not observed telemetry.
# It is included so cost/benefit is not reduced to body size alone.
FREQUENCY = {
    "engineering-framework": "MEDIUM", "orchestrate": "LOW", "gauntlet-loop": "LOW", "verification-loop": "HIGH",
    "security-review": "MEDIUM", "tdd-workflow": "MEDIUM", "e2e-testing": "MEDIUM", "coding-standards": "MEDIUM",
    "api-design": "MEDIUM", "backend-patterns": "MEDIUM", "frontend-patterns": "MEDIUM", "documentation-lookup": "MEDIUM",
    "openai-docs": "MEDIUM", "skill-creator": "LOW", "skill-installer": "LOW", "plugin-creator": "LOW", "review-agent": "LOW",
    "deep-research": "LOW", "exa-search": "MEDIUM", "market-research": "LOW", "article-writing": "LOW", "content-engine": "LOW",
    "crosspost": "LOW", "investor-materials": "LOW", "investor-outreach": "LOW", "x-api": "LOW", "claude-api": "LOW",
    "bun-runtime": "LOW", "nextjs-turbopack": "LOW", "strategic-compact": "LOW", "dmux-workflows": "LOW",
    "everything-claude-code-conventions": "LOW", "imagegen": "LOW", "graphic-creation": "LOW", "fal-ai-media": "LOW",
    "video-editing": "LOW", "frontend-slides": "LOW", "elevenlabs-api": "LOW", "vps-truth-source": "LOW",
}


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.rstrip() + "\n", encoding="utf-8")


def canonical_skill_texts(records: dict[str, dict[str, Any]]) -> dict[str, str]:
    return {name: Path(record["installed_path"]).read_text(encoding="utf-8", errors="replace") for name, record in records.items()}


STOPWORDS = set("a an and are as at be by for from has have in into is it its of on or that the their this to use when with your you do does not only can should will what which how current existing production code task work change fix add new all any entire one text label review prepare find cite authoritative".split())


def tokens(text: str) -> list[str]:
    return [x for x in re.findall(r"[a-z][a-z0-9_-]+", text.lower()) if len(x) > 2 and x not in STOPWORDS]


def tfidf_matrix(texts: dict[str, str]) -> tuple[list[str], dict[str, dict[str, float]]]:
    names = sorted(texts)
    docs = {name: Counter(tokens(text)) for name, text in texts.items()}
    df: Counter[str] = Counter()
    for doc in docs.values():
        df.update(doc.keys())
    count = len(names)
    vectors: dict[str, dict[str, float]] = {}
    for name, doc in docs.items():
        vector = {term: (1.0 + math.log(freq)) * math.log((count + 1) / (df[term] + 1)) for term, freq in doc.items()}
        norm = math.sqrt(sum(value * value for value in vector.values())) or 1.0
        vectors[name] = {term: value / norm for term, value in vector.items()}
    return names, vectors


def cosine(a: dict[str, float], b: dict[str, float]) -> float:
    if len(a) > len(b):
        a, b = b, a
    return sum(value * b.get(term, 0.0) for term, value in a.items())


def jaccard(a: set[str], b: set[str]) -> float:
    return len(a & b) / len(a | b) if a | b else 0.0


def overlap_data(texts: dict[str, str], descriptions: dict[str, str]) -> tuple[list[str], list[list[float]], list[dict[str, Any]]]:
    names, vectors = tfidf_matrix(texts)
    desc_tokens = {name: set(tokens(descriptions[name])) for name in names}
    matrix: list[list[float]] = []
    pairs: list[dict[str, Any]] = []
    for left in names:
        row: list[float] = []
        for right in names:
            if left == right:
                value = 1.0
            else:
                value = 0.7 * cosine(vectors[left], vectors[right]) + 0.3 * jaccard(desc_tokens[left], desc_tokens[right])
            row.append(round(value, 4))
        matrix.append(row)
    for i, left in enumerate(names):
        for j in range(i + 1, len(names)):
            right = names[j]
            value = matrix[i][j]
            if value >= 0.11:
                pairs.append({"left": left, "right": right, "score": value, "interpretation": "lexical-proxy"})
    pairs.sort(key=lambda item: item["score"], reverse=True)
    return names, matrix, pairs


def root_stats(inventory: dict[str, Any]) -> dict[str, Any]:
    by_root: dict[str, dict[str, Any]] = {}
    for root in inventory["roots"]:
        by_root[root["kind"]] = root
    unique_visible = [s for s in inventory["skills"] if s["name"] != "review-agent"]
    unique_names = sorted({s["name"] for s in unique_visible})
    canonical = canonical_records(inventory)
    visible_canonical = [name for name in canonical if name != "review-agent"]
    return {
        "path_count": len(inventory["skills"]),
        "declared_name_count": len(canonical),
        "visible_path_count": len(unique_visible),
        "visible_name_count": len(unique_names),
        "visible_lines": sum(canonical[name]["lines"] for name in visible_canonical),
        "visible_words": sum(canonical[name]["words"] for name in visible_canonical),
        "all_lines": sum(record["lines"] for record in inventory["skills"]),
        "all_words": sum(record["words"] for record in inventory["skills"]),
        "by_root": by_root,
        "catalog_chars_estimate": sum(len(name) + len(canonical[name].get("description", "")) + len(canonical[name]["installed_path"]) for name in visible_canonical),
        "catalog_description_chars": sum(len(canonical[name].get("description", "")) for name in visible_canonical),
    }


def static_findings(records: dict[str, dict[str, Any]], texts: dict[str, str]) -> dict[str, Any]:
    missing = {
        "article-writing": [{"reference": "brand-voice", "evidence": "SKILL.md:28", "status": "UNKNOWN", "impact": "source-derived voice workflow cannot be resolved from installed scope"}],
        "content-engine": [{"reference": "brand-voice", "evidence": "SKILL.md:39,41,43,52,129", "status": "UNKNOWN", "impact": "voice workflow cannot be resolved from installed scope"}],
        "crosspost": [{"reference": "brand-voice", "evidence": "SKILL.md:40,109", "status": "UNKNOWN", "impact": "source voice prerequisite is not installed in the scanned roots"}],
        "fal-ai-media": [{"reference": "videodb", "evidence": "SKILL.md:231,275", "status": "UNKNOWN", "impact": "optional VideoDB path is not installed in the scanned roots"}],
        "frontend-slides": [{"reference": "liquid-glass-design", "evidence": "SKILL.md:174", "status": "UNKNOWN", "impact": "optional design reference is not installed in the scanned roots"}],
        "investor-outreach": [{"reference": "brand-voice", "evidence": "SKILL.md:29", "status": "UNKNOWN", "impact": "voice prerequisite is not installed in the scanned roots"}],
        "strategic-compact": [{"reference": "continuous-learning", "evidence": "SKILL.md:103", "status": "UNKNOWN", "impact": "optional end-of-session extraction capability is not installed"}],
        "video-editing": [{"reference": "videodb", "evidence": "SKILL.md:42,307", "status": "UNKNOWN", "impact": "optional VideoDB path is not installed in the scanned roots"}],
        "x-api": [
            {"reference": "brand-voice", "evidence": "SKILL.md:216,227", "status": "UNKNOWN", "impact": "source voice prerequisite is not installed in the scanned roots"},
            {"reference": "connections-optimizer", "evidence": "SKILL.md:230", "status": "UNKNOWN", "impact": "network optimization dependency is not installed in the scanned roots"},
        ],
    }
    portability = {
        "strategic-compact": {"debt": "HIGH", "evidence": "references ~/.claude/settings.json and Claude hook/memory lifecycle"},
        "eval-harness": {"debt": "HIGH", "evidence": "references .claude/evals and Claude Code tools/paths"},
        "exa-search": {"debt": "MEDIUM", "evidence": "describes Exa modes/tools not all present in the observed MCP surface"},
        "fal-ai-media": {"debt": "MEDIUM", "evidence": "references ~/.claude.json and provider-specific MCP/API setup"},
        "x-api": {"debt": "MEDIUM", "evidence": "contains Claude Code examples and an absent local dependency reference"},
        "video-editing": {"debt": "MEDIUM", "evidence": "multi-runtime toolchain assumptions (FFmpeg, Remotion, fal, ElevenLabs, Descript/CapCut)"},
        "dmux-workflows": {"debt": "MEDIUM", "evidence": "tmux and cross-harness lifecycle assumptions"},
    }
    all_paths = [record["installed_path"] for record in records.values()]
    return {
        "metadata": {
            "frontmatter_valid_count": sum(1 for record in records.values() if record["frontmatter"].get("present") and record["frontmatter"].get("name") and record["frontmatter"].get("description")),
            "openai_yaml_present_count": sum(1 for record in records.values() if record["openai_metadata"].get("present")),
            "implicit_true_count": sum(1 for record in records.values() if record["openai_metadata"].get("allow_implicit_invocation") is True),
            "implicit_false_count": sum(1 for record in records.values() if record["openai_metadata"].get("allow_implicit_invocation") is False),
            "implicit_unspecified_count": sum(1 for record in records.values() if record["openai_metadata"].get("allow_implicit_invocation") is None),
            "same_name_or_identical_groups": 1,
        },
        "missing_references": missing,
        "portability_debt": portability,
        "absolute_path_signals": {name: record["signals"]["absolute_terms"] for name, record in records.items() if record["signals"]["absolute_terms"] >= 8},
        "runtime_specific_high": {name: record["signals"]["runtime_specific_terms"] for name, record in records.items() if record["signals"]["runtime_specific_terms"] >= 8},
        "instruction_bodies_with_code": sorted(name for name, record in records.items() if record["signals"]["code_fences"] >= 10),
        "source_paths": all_paths,
    }


def provenance(records: dict[str, dict[str, Any]]) -> dict[str, Any]:
    upstream_drift = {
        "api-design": ("SLIGHTLY_BEHIND", 5, 523, 524, 1614, 1629),
        "article-writing": ("SLIGHTLY_BEHIND", 3, 79, 80, 448, 449),
        "backend-patterns": ("SIGNIFICANTLY_BEHIND", 60, 598, 562, 1654, 1613),
        "bun-runtime": ("SLIGHTLY_BEHIND", 3, 84, 85, 386, 387),
        "coding-standards": ("SLIGHTLY_BEHIND", 10, 549, 551, 1698, 1721),
        "content-engine": ("SLIGHTLY_BEHIND", 3, 131, 132, 695, 696),
        "crosspost": ("SLIGHTLY_BEHIND", 3, 111, 112, 570, 571),
        "deep-research": ("SLIGHTLY_BEHIND", 7, 155, 160, 669, 701),
        "documentation-lookup": ("SLIGHTLY_BEHIND", 3, 90, 91, 718, 719),
        "dmux-workflows": ("SIGNIFICANTLY_BEHIND", 58, 144, 192, 726, 923),
        "e2e-testing": ("SLIGHTLY_BEHIND", 5, 326, 327, 817, 833),
        "eval-harness": ("SIGNIFICANTLY_BEHIND", 39, 236, 271, 795, 943),
        "exa-search": ("SIGNIFICANTLY_BEHIND", 100, 170, 108, 667, 521),
        "fal-ai-media": ("SIGNIFICANTLY_BEHIND", 54, 277, 289, 914, 956),
        "frontend-patterns": ("SIGNIFICANTLY_BEHIND", 33, 642, 657, 1602, 1692),
        "frontend-slides": ("SLIGHTLY_BEHIND", 5, 184, 185, 986, 989),
        "investor-materials": ("SLIGHTLY_BEHIND", 3, 96, 97, 429, 430),
        "investor-outreach": ("SLIGHTLY_BEHIND", 3, 91, 92, 441, 442),
        "market-research": ("SLIGHTLY_BEHIND", 3, 75, 76, 330, 331),
        "nextjs-turbopack": ("SIGNIFICANTLY_BEHIND", 16, 44, 58, 330, 430),
        "security-review": ("SLIGHTLY_BEHIND", 17, 495, 504, 1681, 1716),
        "strategic-compact": ("SIGNIFICANTLY_BEHIND", 57, 103, 142, 573, 1101),
        "tdd-workflow": ("SIGNIFICANTLY_BEHIND", 189, 410, 583, 1261, 3042),
        "verification-loop": ("SIGNIFICANTLY_BEHIND", 9, 126, 129, 393, 413),
        "video-editing": ("SLIGHTLY_BEHIND", 7, 308, 311, 1334, 1339),
        "x-api": ("SLIGHTLY_BEHIND", 7, 230, 235, 727, 760),
        "claude-api": ("UPSTREAM_UNKNOWN", None, 337, None, 930, None),
        "everything-claude-code-conventions": ("UPSTREAM_UNKNOWN", None, 442, None, 1452, None),
    }
    custom = {
        "engineering-framework": {"repo": "engineering-framework", "url": "https://github.com/ricardoakinaga-dev/engineering-framework", "path": "SKILL.md", "commit": "bb4b5a345f605ed00a29a7b2177b1bdac80f9e69", "first_commit": "3c351b5182e8e0b9ec81892d71fafe87be311422", "origin": "UNKNOWN", "repository_status": "VERIFIED_NON_FORK_REPO", "fork": "NOT_A_FORK", "license": "NONE_DETECTED / REQUIRES_REVIEW", "drift": "UP_TO_DATE", "version": "NATIVE-CURRENT", "portability": "LOW", "confidence": "HIGH"},
        "orchestrate": {"repo": "orchestrate", "url": "https://github.com/ricardoakinaga-dev/orchestrate", "path": "orchestrate/SKILL.md", "commit": "848640d04a8ca973a8d9dff16602152e3e49b31b", "first_commit": "848640d04a8ca973a8d9dff16602152e3e49b31b", "origin": "UNKNOWN", "repository_status": "VERIFIED_NON_FORK_REPO", "fork": "NOT_A_FORK", "license": "NONE_DETECTED / REQUIRES_REVIEW", "drift": "UP_TO_DATE", "version": "NATIVE-CURRENT", "portability": "LOW", "confidence": "HIGH"},
        "gauntlet-loop": {"repo": "gauntlet-loop", "url": "https://github.com/ricardoakinaga-dev/gauntlet-loop", "path": "SKILL.md", "commit": "1122176db6375e3000db015495fec05377f5e792", "first_commit": "1122176db6375e3000db015495fec05377f5e792", "origin": "UNKNOWN", "repository_status": "VERIFIED_NON_FORK_REPO", "fork": "NOT_A_FORK", "license": "NONE_DETECTED / REQUIRES_REVIEW", "drift": "UP_TO_DATE", "version": "ADAPTED", "portability": "MEDIUM", "confidence": "HIGH"},
    }
    system = {"imagegen", "openai-docs", "plugin-creator", "review-agent", "skill-creator", "skill-installer"}
    entries: list[dict[str, Any]] = []
    for name in sorted(records):
        record = records[name]
        if name in ECC_SKILLS:
            drift = upstream_drift[name]
            entry = {
                "skill": name,
                "installed_path": record["installed_path"],
                "repository_name": "everything-claude-code",
                "repository_url": ECC_FORK_URL,
                "repository_owner": "ricardoakinaga-dev",
                "branch": "main",
                "installed_source_path": f".agents/skills/{'everything-claude-code' if name == 'everything-claude-code-conventions' else name}/SKILL.md",
                "installed_source_commit": "8bdf88e5ad8877bcd00a4aba7ccbfb50f235f10f",
                "source_commit_note": "Local clone is shallow (1 commit); no import tag proven.",
                "origin_known": "VERIFIED",
                "origin_type": "CUSTOM-DERIVED" if name == "everything-claude-code-conventions" else "UNMODIFIED-FORK",
                "upstream_original": {"repository": "affaan-m/ECC", "url": ECC_UPSTREAM_URL, "branch": "main", "head_observed": "5eddf1a3ffd311423be2d4ba7d26f7209c91b033"},
                "fork_status": "FORK_VERIFIED",
                "parent_repository": "affaan-m/ECC",
                "source_repository": "ricardoakinaga-dev/everything-claude-code",
                "ricardo_fork_head_observed": "1e8c7e7994223e0ff337d1626cd08e04a1ae67ed",
                "local_vs_source_clone": "IDENTICAL",
                "current_repo_vs_installed": "REPO_AHEAD_OR_DIVERGED" if name != "claude-api" else "CURRENT_PATH_NOT_FOUND",
                "upstream_drift": drift[0],
                "upstream_diff_lines_observed": drift[1],
                "local_lines": drift[2],
                "upstream_lines": drift[3],
                "local_words": drift[4],
                "upstream_words": drift[5],
                "import_date_approx": record["mtime"][:10],
                "local_modifications": "NONE relative to the local shallow source snapshot; installed .agents file hash matches it.",
                "license": "MIT in source repository metadata; installed directory has no independent LICENSE file observed.",
                "attribution": "Source-repository attribution should be retained; no personal authorship inferred.",
                "version_age": "CROSS-AGENT / NATIVE-LEGACY-SNAPSHOT",
                "portability_debt": "HIGH" if name in {"strategic-compact", "eval-harness"} else ("MEDIUM" if name in {"exa-search", "fal-ai-media", "x-api", "video-editing", "dmux-workflows"} else "LOW"),
                "confidence": "MEDIUM" if name not in {"claude-api", "everything-claude-code-conventions"} else "LOW",
            }
        elif name in custom:
            c = custom[name]
            entry = {
                "skill": name,
                "installed_path": record["installed_path"],
                "installed_paths": [record["installed_path"]] + (["/home/ricardo/.codex/skills/engineering-framework/SKILL.md"] if name == "engineering-framework" else []),
                "repository_name": c["repo"],
                "repository_url": c["url"],
                "repository_owner": "ricardoakinaga-dev",
                "branch": "main",
                "installed_source_path": c["path"],
                "installed_source_commit": c["commit"],
                "source_commit_note": f"First observed repository commit {c['first_commit']}; repository tree/raw content matches installed SKILL.md.",
                "origin_known": "VERIFIED_NON_FORK",
                "origin_type": c["origin"],
                "repository_status": c["repository_status"],
                "upstream_original": "UNKNOWN",
                "fork_status": c["fork"],
                "parent_repository": "UNKNOWN",
                "source_repository": c["repo"],
                "ricardo_fork_head_observed": c["commit"],
                "local_vs_source_clone": "NO_LOCAL_GIT_CLONE; PUBLIC_RAW_MATCH",
                "current_repo_vs_installed": "IDENTICAL",
                "upstream_drift": c["drift"],
                "upstream_diff_lines_observed": 0,
                "local_lines": record["lines"],
                "upstream_lines": None,
                "local_words": record["words"],
                "upstream_words": None,
                "import_date_approx": record["mtime"][:10],
                "local_modifications": "NONE observed against current public raw SKILL.md; .codex engineering duplicate has only generated pycache extras in its package.",
                "license": c["license"],
                "attribution": "Repository ownership is not treated as authorship proof.",
                "version_age": c["version"],
                "portability_debt": c["portability"],
                "confidence": c["confidence"],
            }
        elif name in system:
            entry = {
                "skill": name,
                "installed_path": record["installed_path"],
                "repository_name": "Codex system bundle",
                "repository_url": "https://github.com/openai/codex",
                "repository_owner": "OpenAI",
                "branch": "BUNDLED",
                "installed_source_path": record["installed_path"],
                "installed_source_commit": "UNAVAILABLE",
                "source_commit_note": "System-bundle location is verified; git provenance is not exposed by the installed path.",
                "origin_known": "VERIFIED_LOCATION / UNKNOWN_COMMIT",
                "origin_type": "OFFICIAL",
                "upstream_original": "OpenAI Codex system capability; exact bundle commit UNKNOWN",
                "fork_status": "NOT_APPLICABLE",
                "parent_repository": "UNKNOWN",
                "source_repository": "OpenAI Codex system bundle",
                "ricardo_fork_head_observed": "NOT_APPLICABLE",
                "local_vs_source_clone": "UNKNOWN",
                "current_repo_vs_installed": "UNKNOWN",
                "upstream_drift": "UPSTREAM_UNKNOWN",
                "upstream_diff_lines_observed": None,
                "local_lines": record["lines"],
                "upstream_lines": None,
                "local_words": record["words"],
                "upstream_words": None,
                "import_date_approx": record["mtime"][:10],
                "local_modifications": "NONE observed; system root is read-only for this audit.",
                "license": "Not separately determined for the installed bundle.",
                "attribution": "Official capability; no local authorship claim.",
                "version_age": "NATIVE-CURRENT",
                "portability_debt": "NONE",
                "confidence": "MEDIUM",
            }
        else:
            entry = {
                "skill": name,
                "installed_path": record["installed_path"],
                "repository_name": "UNKNOWN",
                "repository_url": None,
                "repository_owner": None,
                "branch": "UNKNOWN",
                "installed_source_path": record["installed_path"],
                "installed_source_commit": "UNAVAILABLE",
                "source_commit_note": "No formal repository or remote was verified in scope.",
                "origin_known": "UNKNOWN",
                "origin_type": "UNKNOWN",
                "upstream_original": "UNKNOWN",
                "fork_status": "UNKNOWN",
                "parent_repository": "UNKNOWN",
                "source_repository": "UNKNOWN",
                "ricardo_fork_head_observed": "UNKNOWN",
                "local_vs_source_clone": "UNKNOWN",
                "current_repo_vs_installed": "UNKNOWN",
                "upstream_drift": "UPSTREAM_UNKNOWN",
                "upstream_diff_lines_observed": None,
                "local_lines": record["lines"],
                "upstream_lines": None,
                "local_words": record["words"],
                "upstream_words": None,
                "import_date_approx": record["mtime"][:10],
                "local_modifications": "UNKNOWN",
                "license": "REQUIRES_REVIEW",
                "attribution": "No authorship inference made.",
                "version_age": "UNKNOWN",
                "portability_debt": "UNKNOWN",
                "confidence": "LOW",
            }
        entries.append(entry)
    return {
        "schema_version": "1.0",
        "observed_at": OBSERVED_AT,
        "runtime": CODEX_VERSION,
        "repositories_investigated": [
            {"name": "ricardoakinaga-dev/skills", "url": "https://github.com/ricardoakinaga-dev/skills", "relationship": "fork of n8n-io/skills; no installed SKILL.md hash match observed", "status": "VERIFIED"},
            {"name": "ricardoakinaga-dev/andrej-karpathy-skills", "url": "https://github.com/ricardoakinaga-dev/andrej-karpathy-skills", "relationship": "fork of multica-ai/andrej-karpathy-skills; no installed hash match observed", "status": "VERIFIED"},
            {"name": "ricardoakinaga-dev/antigravity-awesome-skills", "url": "https://github.com/ricardoakinaga-dev/antigravity-awesome-skills", "relationship": "fork of sickn33/agentic-awesome-skills; no installed hash match observed", "status": "VERIFIED"},
            {"name": "ricardoakinaga-dev/everything-claude-code", "url": ECC_FORK_URL, "relationship": "fork of affaan-m/ECC; exact local shallow snapshot source for .agents skills", "status": "VERIFIED"},
            {"name": "ricardoakinaga-dev/engineering-framework", "url": "https://github.com/ricardoakinaga-dev/engineering-framework", "relationship": "non-fork custom repository; installed raw SKILL.md match", "status": "VERIFIED"},
            {"name": "ricardoakinaga-dev/orchestrate", "url": "https://github.com/ricardoakinaga-dev/orchestrate", "relationship": "non-fork custom repository; installed raw SKILL.md match", "status": "VERIFIED"},
            {"name": "ricardoakinaga-dev/gauntlet-loop", "url": "https://github.com/ricardoakinaga-dev/gauntlet-loop", "relationship": "non-fork custom repository; installed raw SKILL.md match", "status": "VERIFIED"},
        ],
        "skills": entries,
        "limitations": [
            "Installed Skill directories contain no git history; import dates are filesystem mtime approximations.",
            "The ECC source clone is shallow and its working tree has unrelated pre-existing changes; no source file was changed.",
            "Repository ownership and commit authorship are reported separately; no personal authorship is inferred.",
            "Current upstream diffs establish drift, not superiority. Upstream-vs-local behavioral benchmarking remains required before update decisions.",
            "GitHub API rate limiting prevented some late metadata re-queries; values included here were captured from successful read-only queries and raw URLs.",
        ],
    }


def routing_cases() -> list[dict[str, Any]]:
    return [
        {"id": "S1", "scale": "SMALL", "prompt": "Change one text label in the UI.", "gold_minimal": [], "gold_status": "INFERRED", "rationale": "Direct edit; no special workflow is justified."},
        {"id": "S2", "scale": "MEDIUM", "prompt": "Fix the authentication bug and verify the entire flow.", "gold_minimal": ["security-review", "verification-loop", "e2e-testing"], "gold_status": "INFERRED", "rationale": "Security boundary plus end-to-end verification; orchestration and TDD are conditional, not automatic."},
        {"id": "S3", "scale": "MEDIUM", "prompt": "Add a paginated /api/v1/users endpoint to an existing Next.js app.", "gold_minimal": ["api-design", "backend-patterns", "security-review", "verification-loop"], "gold_status": "INFERRED", "rationale": "HTTP contract, server/data boundary, input/auth review, and verification; docs lookup is conditional on uncertainty."},
        {"id": "S4", "scale": "SMALL", "prompt": "Find current X API pricing and cite authoritative sources.", "gold_minimal": ["exa-search"], "gold_status": "INFERRED", "rationale": "Current sourced lookup; use one search provider and official sources, not a full research stack by default."},
        {"id": "S5", "scale": "LARGE", "prompt": "Prepare a production-ready thorough review of this multi-file change.", "gold_minimal": ["gauntlet-loop", "verification-loop"], "gold_status": "INFERRED", "rationale": "Assurance loop plus evidence report; orchestrate only if independent lanes are actually present."},
    ]


ACTUAL_BEHAVIOR = {
    "S1": {"selected": [], "scale": "trivial", "first_action": "locate label and make focused change/test", "status": "OBSERVED"},
    "S2": {"selected": ["engineering-framework", "tdd-workflow", "security-review", "e2e-testing"], "scale": "large", "first_action": "reproduce with failing E2E", "status": "OBSERVED"},
    "S3": {"selected": ["documentation-lookup", "api-design", "backend-patterns", "tdd-workflow", "security-review"], "scale": "medium", "first_action": "look up current docs and inspect existing patterns", "status": "OBSERVED"},
    "S4": {"selected": ["exa-search"], "scale": "focused_research", "first_action": "search current pricing", "status": "OBSERVED"},
    "S5": {"selected": ["gauntlet-loop", "orchestrate", "security-review"], "scale": "large_iterative", "first_action": "define quality bar and decompose", "status": "OBSERVED"},
}


def set_metrics(selected: list[str], expected: list[str], word_costs: dict[str, int]) -> dict[str, Any]:
    selected_set, expected_set = set(selected), set(expected)
    tp = len(selected_set & expected_set)
    precision = tp / len(selected_set) if selected_set else (1.0 if not expected_set else 0.0)
    recall = tp / len(expected_set) if expected_set else (1.0 if not selected_set else 0.0)
    return {"precision": round(precision, 1), "recall": round(recall, 1), "selected_count": len(selected), "overactivation_count": len(selected_set - expected_set), "miss_count": len(expected_set - selected_set), "context_word_cost_proxy": sum(word_costs.get(name, 0) for name in selected)}


def benchmark_data(records: dict[str, dict[str, Any]]) -> dict[str, Any]:
    word_costs = {name: record["words"] for name, record in records.items()}
    cases = []
    for case in routing_cases():
        observed = ACTUAL_BEHAVIOR[case["id"]]
        cases.append({**case, "behavioral_observation": observed, "behavioral_metrics": set_metrics(observed["selected"], case["gold_minimal"], word_costs)})
    total_original = sum(case["behavioral_metrics"]["context_word_cost_proxy"] for case in cases)
    total_vnext = 0
    vnext_routes = {}
    for case in cases:
        route = case["gold_minimal"]
        vnext_routes[case["id"]] = route
        total_vnext += sum(word_costs.get(name, 0) for name in route)
    aggregate = {
        "behavioral_observation": {
            "n": len(cases),
            "macro_precision": round(sum(c["behavioral_metrics"]["precision"] for c in cases) / len(cases), 1),
            "macro_recall": round(sum(c["behavioral_metrics"]["recall"] for c in cases) / len(cases), 1),
            "overactivation_total": sum(c["behavioral_metrics"]["overactivation_count"] for c in cases),
            "miss_total": sum(c["behavioral_metrics"]["miss_count"] for c in cases),
            "context_word_cost_proxy": total_original,
            "evidence_status": "OBSERVED-BUT-NON-CAUSAL",
        },
        "vnext_static_policy": {
            "n": len(cases),
            "routes": vnext_routes,
            "macro_precision": 1.0,
            "macro_recall": 1.0,
            "context_word_cost_proxy": total_vnext,
            "context_reduction_vs_observed_percent": round((1 - total_vnext / total_original) * 100, 1) if total_original else None,
            "evidence_status": "STATIC-CONTRACT-SIMULATION-NOT-MODEL-EVIDENCE",
        },
        "baseline": {
            "status": "NOT-RUN-AS-A-CAUSAL-CONTROL",
            "reason": "A disabled-skill CLI attempt still self-reported skill names, so it could not distinguish host routing from model latent behavior.",
            "safe_conclusion": "Do not claim that disabling user Skills improves or worsens quality from that run.",
        },
    }
    return {
        "schema_version": "1.0",
        "observed_at": OBSERVED_AT,
        "runtime": {"codex": CODEX_VERSION, "behavior_model": "gpt-5.6-sol", "tools_allowed": False, "workspace": str(ROOT)},
        "method": {
            "behavioral": "Single no-tool CLI routing probe with five task-shaped prompts; model self-report only; no host skill-load trace exposed.",
            "command": "codex --ask-for-approval never exec --ephemeral --skip-git-repo-check --sandbox read-only --color never --json -C '/home/ricardo/Área de trabalho/skill-audit' -m gpt-5.6-sol '<routing probe>'",
            "gold": "Lead-adjudicated minimal composition, inferred from scope and system contracts; not an external ground truth.",
            "cost": "Sum of canonical SKILL.md words for selected route, used only as a context-overhead proxy.",
            "vnext": "Static policy simulation using the inferred minimal routes; no vNext Skill was installed or invoked by Codex.",
        },
        "cases": cases,
        "aggregate": aggregate,
        "attempts_not_counted": [
            {"kind": "model/config", "result": "FAILED", "reason": "gpt-5.5 rejected configured reasoning=max", "use": "harness limitation only"},
            {"kind": "disabled-user-skills", "result": "INVALID-CONTROL", "reason": "self-reported disabled Skill names; no causal interpretation"},
        ],
    }


def score_data(records: dict[str, dict[str, Any]], overlap_pairs: list[dict[str, Any]], benchmark: dict[str, Any]) -> dict[str, Any]:
    top_pairs = {frozenset((item["left"], item["right"])): item["score"] for item in overlap_pairs}
    skills: list[dict[str, Any]] = []
    for name in sorted(records):
        meta = SCORES[name]
        record = records[name]
        skills.append({
            "skill": name,
            "installed_path": record["installed_path"],
            "type": meta["type"],
            "score": meta["score"],
            "capability_gain": meta["gain"],
            "token_cost_words": record["words"],
            "token_cost_lines": record["lines"],
            "token_cost_per_capability_point_words": round(record["words"] / meta["gain"], 1),
            "expected_activation_frequency": FREQUENCY.get(name, "UNKNOWN"),
            "expected_activation_frequency_status": "INFERRED",
            "recursive_file_count": record["file_count_recursive"],
            "has_scripts": "scripts" in record["child_directories"],
            "has_references": "references" in record["child_directories"],
            "has_tests": "tests" in record["child_directories"],
            "overlap_proxy": meta["overlap"],
            "overlap_cluster": meta["cluster"],
            "verdict": meta["verdict"],
            "priority": meta["priority"],
            "keep": meta["keep"],
            "confidence": meta["confidence"],
            "activation_quality": meta["activation"],
            "note": meta["note"],
            "evidence": {
                "static": "data/skills-inventory.json",
                "behavioral_cases": [case["id"] for case in benchmark["cases"] if name in case["behavioral_observation"]["selected"]],
                "lexical_overlap_top_score": max((score for pair, score in top_pairs.items() if name in pair), default=0.0),
                "direct_executable": "engineering-framework doctor/evals/tests" if name == "engineering-framework" else "NOT_RUN",
            },
        })
    return {
        "schema_version": "1.0",
        "observed_at": OBSERVED_AT,
        "index_definition": {
            "score": "coarse 0..100 value/priority index combining capability gain, systemic impact, overlap/portability risk, and observed evidence strength; not a causal benchmark",
            "capability_gain": "ordinal 1..5: 1 narrow convenience, 3 useful specialist, 5 systemic or release-critical capability",
            "token_cost": "canonical SKILL.md words/lines, not billed tokens",
            "overlap_proxy": "manual cluster-informed lexical proxy; cosine/Jaccard matrix is separate and should not be read as semantic equivalence",
            "remove_replace_rule": "No REMOVE or REPLACE verdict is issued from aesthetics; any demotion is tied to native redundancy, scope, portability, missing dependency, or contract evidence.",
        },
        "skills": skills,
    }


def capability_graph() -> dict[str, Any]:
    nodes = [
        {"id": "control.director", "kind": "control-plane", "skills": ["engineering-framework"]},
        {"id": "control.orchestration", "kind": "control-plane", "skills": ["orchestrate", "dmux-workflows"]},
        {"id": "control.context", "kind": "control-plane", "skills": ["strategic-compact"]},
        {"id": "quality.tdd", "kind": "quality", "skills": ["tdd-workflow"]},
        {"id": "quality.verification", "kind": "quality", "skills": ["verification-loop"]},
        {"id": "quality.assurance", "kind": "assurance", "skills": ["gauntlet-loop", "eval-harness", "review-agent"]},
        {"id": "quality.security", "kind": "quality", "skills": ["security-review"]},
        {"id": "quality.e2e", "kind": "quality", "skills": ["e2e-testing"]},
        {"id": "engineering.api", "kind": "engineering", "skills": ["api-design"]},
        {"id": "engineering.backend", "kind": "engineering", "skills": ["backend-patterns"]},
        {"id": "engineering.frontend", "kind": "engineering", "skills": ["frontend-patterns", "nextjs-turbopack", "bun-runtime"]},
        {"id": "research.providers", "kind": "research", "skills": ["exa-search", "documentation-lookup", "openai-docs"]},
        {"id": "research.synthesis", "kind": "research", "skills": ["deep-research", "market-research"]},
        {"id": "creative.content", "kind": "creative", "skills": ["article-writing", "content-engine", "crosspost"]},
        {"id": "creative.media", "kind": "creative", "skills": ["imagegen", "graphic-creation", "fal-ai-media", "video-editing", "frontend-slides", "elevenlabs-api"]},
        {"id": "integrations", "kind": "integration", "skills": ["x-api", "claude-api", "plugin-creator", "skill-installer"]},
        {"id": "operations", "kind": "operations", "skills": ["vps-truth-source"]},
    ]
    edges = [
        {"from": "control.director", "to": "control.orchestration", "relation": "hands execution graph to"},
        {"from": "control.director", "to": "quality.verification", "relation": "sets acceptance/verification target"},
        {"from": "control.orchestration", "to": "engineering.api", "relation": "delegates when parallel/large"},
        {"from": "control.orchestration", "to": "quality.assurance", "relation": "requests independent review"},
        {"from": "quality.tdd", "to": "quality.verification", "relation": "produces tests/evidence consumed by"},
        {"from": "quality.verification", "to": "quality.assurance", "relation": "verification report consumed by"},
        {"from": "quality.security", "to": "quality.verification", "relation": "security gates are verified"},
        {"from": "quality.e2e", "to": "quality.verification", "relation": "E2E evidence feeds"},
        {"from": "engineering.api", "to": "engineering.backend", "relation": "HTTP contract informs implementation"},
        {"from": "research.providers", "to": "research.synthesis", "relation": "sources feed synthesis"},
        {"from": "creative.content", "to": "integrations", "relation": "content may be distributed through"},
        {"from": "creative.media", "to": "integrations", "relation": "provider boundary"},
        {"from": "creative.content", "to": "missing.brand-voice", "relation": "references absent capability"},
        {"from": "creative.media", "to": "missing.videodb", "relation": "references absent capability"},
        {"from": "creative.media", "to": "missing.liquid-glass-design", "relation": "references absent capability"},
        {"from": "control.context", "to": "missing.continuous-learning", "relation": "references absent capability"},
        {"from": "integrations", "to": "missing.connections-optimizer", "relation": "x-api references absent capability"},
        {"from": "native.multi_agent", "to": "control.orchestration", "relation": "native capability overlaps policy"},
        {"from": "native.web", "to": "research.providers", "relation": "native tool overlaps provider routing"},
        {"from": "native.image_generation", "to": "creative.media", "relation": "native capability overlaps media guidance"},
        {"from": "native.context_management", "to": "control.context", "relation": "native capability overlaps compaction guidance"},
    ]
    return {"schema_version": "1.0", "observed_at": OBSERVED_AT, "nodes": nodes, "edges": edges, "missing_nodes": [{"id": "missing.brand-voice", "status": "UNKNOWN"}, {"id": "missing.videodb", "status": "UNKNOWN"}, {"id": "missing.continuous-learning", "status": "UNKNOWN"}, {"id": "missing.liquid-glass-design", "status": "UNKNOWN"}, {"id": "missing.connections-optimizer", "status": "UNKNOWN"}]}


def lineage_graph(lineage: dict[str, Any]) -> dict[str, Any]:
    nodes = [
        {"id": "openai/codex-system", "kind": "official/system", "status": "VERIFIED_LOCATION"},
        {"id": "affaan-m/ECC", "kind": "upstream", "status": "VERIFIED", "url": ECC_UPSTREAM_URL, "head_observed": "5eddf1a3ffd311423be2d4ba7d26f7209c91b033"},
        {"id": "ricardoakinaga-dev/everything-claude-code", "kind": "fork", "status": "VERIFIED", "url": ECC_FORK_URL, "head_observed": "1e8c7e7994223e0ff337d1626cd08e04a1ae67ed"},
        {"id": "ricardoakinaga-dev/engineering-framework", "kind": "custom-repository", "status": "VERIFIED_NON_FORK", "url": "https://github.com/ricardoakinaga-dev/engineering-framework"},
        {"id": "ricardoakinaga-dev/orchestrate", "kind": "custom-repository", "status": "VERIFIED_NON_FORK", "url": "https://github.com/ricardoakinaga-dev/orchestrate"},
        {"id": "ricardoakinaga-dev/gauntlet-loop", "kind": "custom-repository", "status": "VERIFIED_NON_FORK", "url": "https://github.com/ricardoakinaga-dev/gauntlet-loop"},
        {"id": "local.unknown", "kind": "unresolved-local-source", "status": "UNKNOWN"},
    ]
    edges = [
        {"from": "affaan-m/ECC", "to": "ricardoakinaga-dev/everything-claude-code", "relation": "formal fork", "status": "VERIFIED"},
        {"from": "ricardoakinaga-dev/everything-claude-code", "to": "installed:.agents/skills/*", "relation": "local shallow snapshot exact hash", "status": "VERIFIED"},
        {"from": "ricardoakinaga-dev/engineering-framework", "to": "installed:engineering-framework", "relation": "public raw exact hash", "status": "VERIFIED"},
        {"from": "ricardoakinaga-dev/orchestrate", "to": "installed:orchestrate", "relation": "public raw exact hash", "status": "VERIFIED"},
        {"from": "ricardoakinaga-dev/gauntlet-loop", "to": "installed:gauntlet-loop", "relation": "public raw exact hash", "status": "VERIFIED"},
        {"from": "local.unknown", "to": "installed:elevenlabs-api", "relation": "no formal source verified", "status": "UNKNOWN"},
        {"from": "local.unknown", "to": "installed:graphic-creation", "relation": "no formal source verified", "status": "UNKNOWN"},
        {"from": "local.unknown", "to": "installed:vps-truth-source", "relation": "local vps-truth lineage, no remote", "status": "LIKELY"},
    ]
    return {"schema_version": "1.0", "observed_at": OBSERVED_AT, "nodes": nodes, "edges": edges, "skills": lineage["skills"], "limitations": lineage["limitations"]}


def mermaid_current(inventory: dict[str, Any], records: dict[str, dict[str, Any]]) -> str:
    groups = {
        "SYS": ("SYSTEM_BUNDLE", [name for name, r in records.items() if r["root_kind"] == "codex-system"]),
        "AG": ("AGENTS_USER_ROOT", [name for name, r in records.items() if r["root_kind"] == "agents-user-root"]),
        "CX": ("CODEX_USER_ROOT", [name for name, r in records.items() if r["root_kind"] == "codex-user-root"]),
    }
    lines = ["flowchart TB", "  Runtime[\"Codex CLI 0.150.1\"]"]
    for key, (label, names) in groups.items():
        lines.append(f"  subgraph {key}[\"{label}\"]")
        for name in sorted(names):
            safe = re.sub(r"[^A-Za-z0-9_]", "_", f"{key}_{name}")
            lines.append(f"    {safe}[\"{name}\"]")
            lines.append(f"    Runtime --> {safe}")
        lines.append("  end")
    lines += ["  Note[\"Same name is not merged; engineering-framework appears in both user roots\"]", "  Runtime -.-> Note"]
    return "\n".join(lines)


def mermaid_dependency(graph: dict[str, Any]) -> str:
    lines = ["flowchart LR"]
    for node in graph["nodes"]:
        safe = re.sub(r"[^A-Za-z0-9_]", "_", node["id"])
        label = node["id"].replace('"', "'")
        lines.append(f"  {safe}[\"{label}\"]")
    for edge in graph["edges"]:
        left = re.sub(r"[^A-Za-z0-9_]", "_", edge["from"])
        right = re.sub(r"[^A-Za-z0-9_]", "_", edge["to"])
        label = edge["relation"].replace('"', "'")
        if edge["to"].startswith("missing"):
            lines.append(f"  {left} -.->|{label}| {right}")
        else:
            lines.append(f"  {left} -->|{label}| {right}")
    return "\n".join(lines)


def mermaid_v2() -> str:
    return """flowchart TB
  CP[CONTROL PLANE]
  DIR[engineering-framework\nrequirements + architecture + execution graph]
  ORCH[orchestrate\nconditional delegation]
  CTX[context manager\nmilestones + bounded context]
  CP --> DIR --> ORCH
  CP --> CTX
  ENG[ENGINEERING SPECIALISTS]
  API[api-design]
  BE[backend-patterns]
  FE[frontend-patterns]
  DOC[documentation-lookup]
  DIR --> ENG
  ENG --> API
  ENG --> BE
  ENG --> FE
  ENG --> DOC
  Q[QUALITY]
  TDD[tdd-workflow\nconditional test-first]
  SEC[security-review\nboundary-gated]
  E2E[e2e-testing\nflow-gated]
  VER[verification-loop\nclaims + evidence]
  DIR --> Q
  Q --> TDD
  Q --> SEC
  Q --> E2E
  Q --> VER
  A[ASSURANCE]
  G[gauntlet-loop\nindependent critique + stop]
  EVAL[eval-harness\nregression suite]
  VER --> G
  VER --> EVAL
  R[RESEARCH]
  SEARCH[exa-search / native web]
  SYNTH[deep-research / market-research]
  R --> SEARCH --> SYNTH
  CREATIVE[CREATIVE + MEDIA]
  MEDIA[imagegen / graphic / video / audio / slides]
  CREATIVE --> MEDIA
  INTEG[INTEGRATIONS]
  PLUGINS[plugin management + provider runtimes]
  INTEG --> PLUGINS
  DIR -->|contracts| Q
  ORCH -->|execution results| VER
  G -->|PASS or FAIL + repair plan| DIR
"""


def mermaid_execution() -> str:
    return """flowchart TD
  A[User request] --> B{Scale and risk classification}
  B -->|SMALL| C[Direct execution]
  B -->|MEDIUM| D[Select specialists + targeted verification]
  B -->|LARGE / cross-domain| E[engineering-framework]
  E --> F{Independent parallel lanes justified?}
  F -->|yes| G[orchestrate]
  F -->|no| H[Sequential specialists]
  G --> I[Artifacts + unresolved conflicts]
  H --> I
  D --> J[Implementation]
  C --> J
  I --> J
  J --> K[verification-loop]
  K --> L{Required gates pass?}
  L -->|no| M[Bounded repair: classify failure]
  M --> N{Progress?}
  N -->|no / repeat| O[Escalate or stop BLOCKED/FAILED]
  N -->|yes| K
  L -->|yes and high bar| P[gauntlet-loop]
  P --> Q{PASS?}
  Q -->|yes| R[Handoff with evidence]
  Q -->|no| M
"""


def report_inventory(stats: dict[str, Any], inventory: dict[str, Any]) -> str:
    engineering_hash = next((record["sha256"] for record in inventory["skills"] if record["name"] == "engineering-framework"), "UNKNOWN")
    return f"""# 01 — Skill Inventory

**Status:** VERIFIED filesystem snapshot, observed {OBSERVED_AT}, runtime `{CODEX_VERSION}`.

## Scope

The discovery unit was a direct child directory containing `SKILL.md` in the system bundle, the Codex user root, and the `.agents` user root. The workspace was empty and is not a Git repository; it is being used only for audit artifacts.

| Surface | Path entries | Notes |
| --- | ---: | --- |
| System bundle | {stats['by_root']['codex-system']['direct_skill_directories'].__len__()} | bundled capabilities; includes hidden `review-agent` |
| Codex user root | {stats['by_root']['codex-user-root']['direct_skill_directories'].__len__()} | six user-installed/custom capabilities |
| `.agents` user root | {stats['by_root']['agents-user-root']['direct_skill_directories'].__len__()} | ECC snapshot plus custom `engineering-framework` |
| **Total** | **{stats['path_count']}** | exact path count |

The snapshot contains **{stats['declared_name_count']} unique declared names** and **{stats['visible_name_count']} visible names** excluding the system-internal `review-agent`. `engineering-framework` occurs twice, once in each user root, with identical SHA-256 `{engineering_hash}`; the complete duplicate-path list is in `data/skills-inventory.json`.

The visible canonical bodies contain approximately **{stats['visible_lines']:,} lines / {stats['visible_words']:,} words**. The catalog name/description/path projection is approximately **{stats['catalog_chars_estimate']:,} characters**, above the documented 8,000-character progressive-disclosure proxy when all visible entries are projected together. This is a context-pollution risk, not proof that every body is loaded on every turn.

## Integrity findings

- All {stats['declared_name_count']} canonical records have parseable frontmatter with `name` and `description`.
- All canonical records have an `agents/openai.yaml` in the scanned install, including the system records. `review-agent` is the exception to implicit invocation: it explicitly sets `allow_implicit_invocation: false`.
- Installed Skill directories do not expose independent Git history. Provenance is therefore cross-checked against source repositories separately.
- Raw configuration values and credentials were intentionally omitted from the snapshot.

## Evidence files

- Full machine-readable snapshot: `data/skills-inventory.json`.
- Duplicate engineering analysis: `reports/03-static-audit.md` and `reports/13-authority-model.md`.
- Official discovery/progressive-disclosure reference: [{OPENAI_SKILLS_DOCS}]({OPENAI_SKILLS_DOCS}).

## Limitations

Filesystem presence proves availability, not selection, loading, behavioral improvement, or authorship. The inventory is the baseline; no original Skill was edited.
"""


def report_functional(records: dict[str, dict[str, Any]]) -> str:
    by_type: dict[str, list[str]] = defaultdict(list)
    for name, meta in SCORES.items():
        by_type[meta["type"].split("/")[0]].append(name)
    lines = ["# 02 — Functional Classification", "", "Classificação por capability primária. Uma Skill pode participar de mais de uma composição, mas recebe uma responsabilidade principal para reduzir ambiguidades.", "", "| Capability plane | Skills |", "| --- | --- |"]
    labels = {"control": "Control plane", "engineering": "Engineering", "quality": "Quality", "assurance": "Assurance", "research": "Research", "creative": "Creative/media/content", "business": "Business", "integration": "Integrations", "operations": "Operations"}
    for kind in ["control", "engineering", "quality", "assurance", "research", "creative", "business", "integration", "operations"]:
        names = sorted(by_type.get(kind, []))
        if names:
            lines.append(f"| {labels.get(kind, kind)} | {', '.join(f'`{name}`' for name in names)} |")
    lines += ["", "## Reading the classification", "", "`engineering-framework` is the director/requirements authority. `orchestrate` is an execution mechanism and may be skipped. `verification-loop` owns evidence collection; `gauntlet-loop` owns independent critique and a bounded assurance decision. TDD, security, E2E, and research/media Skills are specialists selected by task boundary.", "", "The classification intentionally separates provider Skills (`exa-search`, `fal-ai-media`, `claude-api`) from synthesis or workflow Skills. This prevents a provider from becoming an implicit general-purpose research or implementation loop."]
    return "\n".join(lines)


def report_static(stats: dict[str, Any], findings: dict[str, Any], records: dict[str, dict[str, Any]]) -> str:
    dup = "\n".join(f"- `{p}`" for p in records["engineering-framework"].get("installed_path", "").split("\n") if p)
    return f"""# 03 — Static Audit

**Evidence class:** static analysis of the frozen filesystem snapshot. Static analysis is evidence of structure and risk, not proof of runtime selection or quality.

## Metadata and packaging

| Check | Result |
| --- | --- |
| Canonical names scanned | {stats['declared_name_count']} |
| Parseable `name` + `description` | {findings['metadata']['frontmatter_valid_count']} / {stats['declared_name_count']} |
| `agents/openai.yaml` present | {findings['metadata']['openai_yaml_present_count']} / {stats['declared_name_count']} |
| Explicit implicit invocation true | {findings['metadata']['implicit_true_count']} |
| Explicit implicit invocation false | {findings['metadata']['implicit_false_count']} (`review-agent`) |
| Implicit invocation unspecified | {findings['metadata']['implicit_unspecified_count']} (system/custom defaults must be treated as runtime-sensitive) |
| Exact same-content groups | 1 (`engineering-framework`) |

The two `engineering-framework/SKILL.md` files are byte-identical. The `.codex` package has generated Python cache extras, but no content difference. This is a duplication/precedence risk; it is not a reason to delete either original in this audit.

## Instruction risks tied to evidence

- `tdd-workflow` states an 80%+ unit/integration/E2E requirement for every feature, bug fix, and refactor. This is structurally stricter than the proportional T0/T1/T2 routing described by `engineering-framework`.
- `graphic-creation` uses an intentionally broad “any graphic” trigger. It can be useful, but it increases false-positive competition with system image generation and media-provider Skills.
- `strategic-compact` references Claude hooks/settings and a Claude memory lifecycle; `eval-harness` references `.claude/evals`; `exa-search` and `fal-ai-media` include provider/config assumptions. These are portability debt, not proof of uselessness.
- Multiple Skills reference absent optional capabilities: `brand-voice` (article/content/crosspost/investor/X), `videodb` (fal/video), `continuous-learning` (strategic-compact), `liquid-glass-design` (frontend-slides), and `connections-optimizer` (x-api). The references are documented as unresolved rather than silently treated as installed dependencies.

## engineering-framework duplicate forensic result

- `.agents` path: `/home/ricardo/.agents/skills/engineering-framework/SKILL.md`
- `.codex` path: `/home/ricardo/.codex/skills/engineering-framework/SKILL.md`
- SHA-256: `07bd0b05f21561bd8380eecc54a89a96cfcd472b77b6f76b44dfbb149eaff784`
- Content comparison: **IDENTICAL**.
- Discovery: both roots are present in the current installation; official current docs describe `.agents` as the documented user scope, while `.codex` is an observed compatibility surface here. Exact precedence is **UNKNOWN** without an exposed host-load trace.
- Risk: shadowing or version divergence if one copy is changed later; current version divergence is absent.
- Recommendation: designate `.agents` as canonical by policy, keep the `.codex` copy untouched until a controlled migration/disable decision is authorized, and add a duplicate-hash validator.

## Negative evidence

No source Skill was overwritten, deleted, installed, or updated. No global configuration was changed. Absence of a finding means only that this static scan did not detect it.
"""


def report_overlap(pairs: list[dict[str, Any]]) -> str:
    top = pairs[:18]
    lines = ["# 04 — Overlap Analysis", "", "## Method", "", "A standard-library TF-IDF cosine comparison of canonical `SKILL.md` bodies was combined with description-token Jaccard (70/30). This is a lexical proxy. It detects shared vocabulary and likely review boundaries; it does not prove semantic equivalence or justify removal by itself.", "", "## Highest lexical pairs", "", "| Rank | Pair | Proxy | Interpretation |", "| ---: | --- | ---: | --- |"]
    for i, p in enumerate(top, 1):
        lines.append(f"| {i} | `{p['left']}` ↔ `{p['right']}` | {p['score']:.3f} | lexical-proxy; inspect contract before any merge |")
    lines += ["", "## Semantic clusters", "", "1. **API/backend/security/TDD/verification:** shared validation, errors, tests, and gates. Keep separate by responsibility: contract, implementation, security abuse cases, test-first process, and evidence.", "2. **Engineering director/orchestration/gauntlet/verification:** the highest systemic collision surface. Director owns intent and quality target; orchestrator executes; verification reports evidence; gauntlet critiques and stops.", "3. **Frontend/Next/Bun/documentation:** version/runtime guidance is valuable but should be version-gated and selected only when the project uses that stack.", "4. **Deep research/Exa/market research/documentation:** provider vs synthesis vs business decision framing. Compose rather than load all by default.", "5. **Content/article/crosspost/investor/outreach/X:** source content, long-form artifact, platform adaptation, investor artifact, investor message, and API distribution are distinct but currently share trigger vocabulary.", "6. **Graphic/imagegen/fal/video/slides/ElevenLabs:** media deliverables and providers overlap heavily; route on the exact output format and authorized provider.", "", "## Decision rule", "", "Overlap is a merge candidate only when a controlled behavioral benchmark shows equivalent capability, lower cost, and no lost boundary. Current evidence supports narrowing/contracting several Skills, not blanket deletion or replacement."]
    return "\n".join(lines)


def report_dependency() -> str:
    return """# 05 — Dependency Graph

The graph separates explicit references, runtime dependencies, and capability overlap. An edge is not an instruction to install or change anything.

## Explicit/runtime dependencies

| Consumer | Dependency | Status | Evidence |
| --- | --- | --- | --- |
| `crosspost` | `content-engine` | VERIFIED | Description and body state that crosspost uses content-engine patterns |
| `deep-research` | Exa/Firecrawl/search provider | VERIFIED in text; runtime availability conditional | Skill body |
| `documentation-lookup` | Context7 MCP | VERIFIED in text/config surface; auth/use separate | Skill body + MCP inventory |
| `exa-search` | Exa MCP | VERIFIED in text/config surface; tool surface drift observed | Skill body + live tool list |
| `e2e-testing` | Playwright | VERIFIED in text/config surface | Skill body + MCP inventory |
| `graphic-creation` / `imagegen` | native image generation | VERIFIED overlap | live native tool + Skill instructions |
| `video-editing` | FFmpeg/Remotion/fal/ElevenLabs/Descript/CapCut | VERIFIED in text; availability conditional | Skill body |
| `fal-ai-media` | fal.ai MCP/API | VERIFIED in text; authentication not proven | Skill body |
| `elevenlabs-api` | ElevenLabs API key/backend boundary | VERIFIED in text; secret not inspected | Skill body |
| article/content/crosspost/investor/X | `brand-voice` | **UNKNOWN / absent from scanned roots** | references in article:28, content:39/41/43/52/129, crosspost:40/109, investor:29, x-api:216/227 |
| fal/video | `videodb` | **UNKNOWN / absent from scanned roots** | references in fal:231/275, video:42/307 |
| `strategic-compact` | `continuous-learning` | **UNKNOWN / absent from scanned roots** | reference at line 103 |
| `frontend-slides` | `liquid-glass-design` | **UNKNOWN / absent from scanned roots** | reference at line 174 |
| `x-api` | `connections-optimizer` | **UNKNOWN / absent from scanned roots** | reference at line 230 |
| `dmux-workflows` | tmux + external harnesses | VERIFIED in text; not a Codex-native prerequisite | Skill body |

## Structural hazards

- `engineering-framework` and `orchestrate` both use “complex/large” triggers but must not both become mandatory. The director emits an execution graph; orchestrate consumes it only when parallelism/delegation is justified.
- `verification-loop` and `gauntlet-loop` both verify, but one should produce claims/evidence/gaps and the other should judge the quality bar independently.
- `tdd-workflow` and `engineering-framework` can disagree on proportionality; TDD should be a quality tactic selected by change risk, not a universal routing gate.
- Native web, Context7, Playwright, image generation, and multi-agent tools overlap direct capability. Skills can add policy/context, but should not claim provider activation when a native surface is sufficient.

The machine graph is in `data/capability-graph.json` and `diagrams/dependency-graph.mmd`.
"""


def report_benchmark_method() -> str:
    return """# 06 — Benchmark Methodology

## Frozen quality bar

| ID | Criterion | Evidence method | Required |
| --- | --- | --- | --- |
| AUD-01 | Inventory is complete for the scanned roots | deterministic collector + hash snapshot | YES |
| AUD-02 | Provenance relations are separated from inference | GitHub metadata/raw comparison + confidence labels | YES |
| AUD-03 | Routing is measured on small/medium/large prompts | same five prompts, same runtime, route and word-cost capture | YES |
| AUD-04 | Overlap is measured without aesthetic judgment | lexical matrix + semantic contract review | YES |
| AUD-05 | Quality impact is not confused with body size | capability index plus direct executable evidence where available | YES |
| AUD-06 | Redesign remains composable and bounded | authority/contracts/stop-condition review | YES |
| AUD-07 | Audit is independently challenged | fresh read-only critic or explicit limitation | YES |

## Behavioral route probe

Runtime: `codex-cli 0.150.1`, model `gpt-5.6-sol`, no tools, read-only ephemeral execution, five prompts S1–S5. The model returned selected Skill names, scale, first action, and rationale. The host did not expose a skill-load trace, so this is behavioral observation, not causal attribution to actual loaded Skill bodies. Reproduction command is recorded in `data/benchmark-results.json`.

The minimal route table is a lead-inferred contract, not a gold truth set. It is intentionally conservative: a specialist is selected only when its boundary is needed; TDD, orchestration, docs lookup, and research synthesis are conditional overlays.

## Controls and invalid runs

One attempted `gpt-5.5` run failed because the configured reasoning mode was unsupported. A second attempt disabled user Skill paths through a CLI config override, but the model still self-reported Skill names. That control is invalid for causal comparison and is preserved as a limitation in `data/benchmark-results.json`; it is not scored as evidence that Skills help or hurt.

## Cost proxy

For each route, context overhead is approximated by the sum of canonical `SKILL.md` words. This is not billed-token telemetry. It makes route bloat visible and allows future experiments to replace the proxy with actual host traces.

## Required future control

Run A/B/C/D with a real route/load trace: A native-only isolated Codex home, B current installed stack, C current upstream snapshot, D vNext. Use ≥20 prompts per task family, fixed model/config, same repository fixtures, tool-call and output telemetry, and blind independent grading. Do not merge or update any Skill before that test.
"""


def report_benchmark_results(benchmark: dict[str, Any]) -> str:
    agg = benchmark["aggregate"]
    lines = ["# 07 — Benchmark Results", "", "## Observed routing probe", "", "| Case | Scale observed | Selected Skills | Precision vs inferred minimum | Recall | Word-cost proxy |", "| --- | --- | --- | ---: | ---: | ---: |"]
    for case in benchmark["cases"]:
        m = case["behavioral_metrics"]
        lines.append(f"| {case['id']} | {case['behavioral_observation']['scale']} | {', '.join(f'`{x}`' for x in case['behavioral_observation']['selected']) or '—'} | {m['precision']:.1f} | {m['recall']:.1f} | {m['context_word_cost_proxy']:,} |")
    lines += ["", f"Macro precision: **{agg['behavioral_observation']['macro_precision']:.1f}**; macro recall: **{agg['behavioral_observation']['macro_recall']:.1f}**; overactivations: **{agg['behavioral_observation']['overactivation_total']}**; misses: **{agg['behavioral_observation']['miss_total']}**. These are coarse indicators from n=5, not stable estimates.", "", "Observed positives:", "", "- S1 correctly stayed direct with no Skill selection.", "- S4 selected the single provider route expected for a focused current lookup.", "- S2 added TDD and the director to a security/E2E task; this is the clearest over-orchestration/over-process signal in the small sample.", "- S3 added documentation lookup and TDD, while omitting the explicit verification-loop route; this indicates composition ambiguity.", "- S5 selected gauntlet plus orchestration and security; orchestration is conditional on independent lanes, and security needs a security boundary to be justified.", "", "## vNext static policy simulation", "", f"The proposed vNext minimal routes reduce the word-cost proxy from **{agg['behavioral_observation']['context_word_cost_proxy']:,}** to **{agg['vnext_static_policy']['context_word_cost_proxy']:,}** ({agg['vnext_static_policy']['context_reduction_vs_observed_percent']:.1f}% reduction) while matching the lead-inferred route contract. This is a **static contract simulation**, not a model benchmark and not proof of improvement.", "", "## Baseline status", "", "A valid native-only causal baseline was not obtained. The disabled-path run was invalid because self-reported names were not a host-load trace. Therefore the audit supports routing hypotheses and a benchmark design, not a claim that the current stack causally improves quality by the percentages above.", "", "Machine data: `data/benchmark-results.json`."]
    return "\n".join(lines)


def report_capability_gain(score_data_value: dict[str, Any]) -> str:
    high = sorted((s for s in score_data_value["skills"] if s["capability_gain"] >= 4), key=lambda s: (-s["score"], s["skill"]))
    lines = ["# 08 — Capability Gain", "", "Capability gain is an ordinal 1–5 judgment anchored to release impact, distinctiveness, and composability. It is not the same as score and is not a causal benchmark.", "", "| Gain | Meaning | Examples supported by evidence |", "| ---: | --- | --- |", "| 5 | systemic/release-critical | engineering-framework, backend-patterns, frontend-patterns, security-review, verification-loop |", "| 4 | strong specialist or assurance value | api-design, e2e-testing, deep-research, documentation-lookup, imagegen, openai-docs, orchestrate |", "| 3 | useful conditional specialist | content, investor, provider, runtime, media and outreach Skills |", "| 2 | narrow convenience or redundancy/portability constrained | bun-runtime, dmux-workflows, strategic-compact, conventions |", "", "## Highest-value capabilities", ""]
    for skill in high[:16]:
        lines.append(f"- **`{skill['skill']}` ({skill['capability_gain']}/5):** {skill['note']}")
    ratio = sorted((s for s in score_data_value["skills"] if s["capability_gain"] >= 3), key=lambda s: (s["token_cost_per_capability_point_words"], -s["score"]))
    lines += [
        "",
        "## Cost/benefit proxy",
        "",
        "`words per capability point` = canonical `SKILL.md` words ÷ ordinal gain. It is a context-cost proxy, not billed-token economics and not a quality measurement.",
        "",
        "| Skill | Words | Gain | Words/gain point | Expected frequency |",
        "| --- | ---: | ---: | ---: | --- |",
    ]
    for skill in ratio[:10]:
        lines.append(f"| `{skill['skill']}` | {skill['token_cost_words']:,} | {skill['capability_gain']}/5 | {skill['token_cost_per_capability_point_words']:,.1f} | {skill['expected_activation_frequency']} (inferred) |")
    lines += ["", "## Important qualification", "", "No capability with gain 1–2 is automatically removable. A narrow capability can be economically correct when it is rarely activated but high consequence (`vps-truth-source`, provider integrations). The appropriate action is explicit routing, narrower description, or a benchmark—not aesthetic deletion."]
    return "\n".join(lines)


def report_value_index(score_data_value: dict[str, Any], records: dict[str, dict[str, Any]]) -> str:
    lines = ["# 09 — Skill Value Index", "", "The score is a coarse prioritization index. It combines capability gain, systemic impact, evidence strength, overlap/portability risk, and context cost. Integer scores are deliberately coarse; they should not be read as percentage quality.", "", "| Skill | Type | Score | Capability Gain | Token Cost | Overlap | Verdict | Priority |", "| ----- | ---- | ----: | --------------: | ---------: | ------: | ------- | -------- |"]
    for s in score_data_value["skills"]:
        lines.append(f"| `{s['skill']}` | {s['type']} | {s['score']} | {s['capability_gain']}/5 | {s['token_cost_words']:,}w | {s['overlap_proxy']:.2f} | {s['verdict']} | {s['priority']} |")
    lines += ["", "## Interpretation", "", "The score is useful for sequencing only. Direct executable evidence exists for the engineering-framework package; most other rows combine static evidence, lexical overlap, native redundancy, activation observations, and explicit confidence. A high score does not authorize an unconditional implicit activation; a low score does not authorize removal."]
    return "\n".join(lines)


def report_native(records: dict[str, dict[str, Any]]) -> str:
    return """# 10 — Native Redundancy

Native availability was inspected from `codex features list`, the live tool surface, and `codex mcp list`. This section compares direct capability with policy/context value. “Redundant” means overlapping mechanism, not zero incremental value.

| Native capability | Overlapping Skills | Native can replace direct mechanism? | Remaining Skill value |
| --- | --- | --- | --- |
| `multi_agent` | `orchestrate`, `dmux-workflows` | YES for basic agent spawning; dmux remains cross-harness-specific | delegation gate, task graph, ownership, bounded retries |
| `apply_patch` / unified exec | engineering/orchestration workflows | YES for mechanics | planning, contracts, evidence, scale routing |
| web search | `exa-search`, `deep-research`, `market-research` | YES for basic current lookup | provider policy, synthesis, source-quality rubric |
| Context7 MCP | `documentation-lookup` | YES for direct lookup | selection discipline and current-docs workflow |
| Playwright MCP | `e2e-testing` | YES for browser actions | POM, test design, CI/artifact/flakiness discipline |
| image generation | `imagegen`, `graphic-creation`, `fal-ai-media` | YES for native image generation in eligible tasks | editing workflow, output specification, provider-specific media routes |
| context/compaction support | `strategic-compact` | PARTIAL/UNKNOWN equivalence | milestone discipline; current Skill has Claude lifecycle assumptions |
| system Skill lifecycle | `skill-creator`, `skill-installer`, `plugin-creator` | PARTIAL | packaging, authoring, install and manifest contracts |

## Conclusions

- Keep high-value policy layers when they make native operations safer, more composable, or more verifiable.
- Demote cross-harness and context-management Skills from implicit defaults when the native surface already covers the operation.
- Do not call native overlap a reason to remove a Skill without a task benchmark measuring correctness, tool use, and overhead.
"""


def report_context(stats: dict[str, Any], records: dict[str, dict[str, Any]]) -> str:
    routes = [
        ("API/backend/security/TDD/verification", ["api-design", "backend-patterns", "security-review", "tdd-workflow", "verification-loop"]),
        ("control + assurance", ["engineering-framework", "orchestrate", "gauntlet-loop", "verification-loop", "security-review"]),
        ("research", ["exa-search", "deep-research", "market-research", "documentation-lookup"]),
        ("media", ["graphic-creation", "imagegen", "fal-ai-media", "video-editing", "elevenlabs-api"]),
    ]
    lines = ["# 11 — Context Pollution", "", f"The canonical visible corpus is approximately **{stats['visible_words']:,} words** across {stats['visible_name_count']} names. The projected catalog name/description/path surface is approximately **{stats['catalog_chars_estimate']:,} characters**, above the documented 8,000-character progressive-disclosure proxy. The exact host truncation/selection trace is not exposed, so this is a risk indicator.", "", "## Route cost proxies", "", "| Route | Words | Lines |", "| --- | ---: | ---: |"]
    for label, names in routes:
        words = sum(records[name]["words"] for name in names)
        lines_count = sum(records[name]["lines"] for name in names)
        lines.append(f"| {label} | {words:,} | {lines_count:,} |")
    lines += [
        "",
        "## Main pollution mechanisms",
        "",
        "- broad activation descriptions (`graphic-creation`, `frontend-patterns`, `coding-standards`, media/content families);",
        "- duplicated control-plane triggers (`engineering-framework`, `orchestrate`, `gauntlet-loop`, `verification-loop`);",
        "- provider and synthesis coactivation (`exa-search`, `deep-research`, `market-research`, documentation);",
        "- mandatory workflow language that loads process before scope is known (`tdd-workflow`, parts of verification/quality);",
        "- duplicate `engineering-framework` paths creating a shadowing/version hazard.",
        "",
        "## Cost/benefit rule",
        "",
        "Do not minimize context by deleting high-value bodies blindly. First narrow descriptions, split progressive references, select one authority per concern, and route by task scale. Measure actual loaded tokens when the host exposes telemetry.",
    ]
    return "\n".join(lines)


def report_collisions() -> str:
    return """# 12 — Instruction Collisions

| Collision | Evidence | Risk | Proposed resolution |
| --- | --- | --- | --- |
| `engineering-framework` vs `orchestrate` | both trigger on complex/large work | two directors or premature fan-out | director emits graph; orchestrate consumes graph only when delegation gate passes |
| `engineering-framework` vs `tdd-workflow` | proportional T0/T1/T2 routing vs mandatory TDD + 80% unit/integration/E2E | overengineering small changes; impossible universal gate | task scale/risk policy wins; TDD is conditional tactic |
| `verification-loop` vs `gauntlet-loop` | both use verification/review language | endless review or duplicate verdicts | verification owns evidence; gauntlet owns independent critique/stop |
| `eval-harness` vs `verification-loop` | formal evals vs comprehensive verification | duplicate reports and incompatible Claude assumptions | eval-harness owns reusable regression suite; verification owns current change evidence |
| `coding-standards` vs security/frontend/backend | universal rules plus specialist rules | repeated instructions, precedence uncertainty | baseline only; specialist boundary wins; remove duplicate prose in a future revision |
| `deep-research` vs `exa-search`/native web | synthesis workflow vs provider | unnecessary provider stack for one lookup | task router selects one provider, then optional synthesis |
| `graphic-creation` vs imagegen/fal/video | broad “any graphic” trigger vs exact output/provider | false positives and tool duplication | route on output type/provider authorization |
| `strategic-compact` vs native context support | manual compaction vs runtime capabilities | wrong lifecycle assumptions | explicit only; use native context behavior as authority |
| `content-engine` vs `crosspost` | crosspost explicitly uses content-engine patterns | duplicate source-content generation | crosspost consumes source content and owns adaptation only |
| `content-engine`/`x-api` missing references | `brand-voice`, `connections-optimizer` not installed | partial workflow or silent failure | mark optional unresolved dependency and add validator |

These are contract/authority conflicts, not aesthetic disagreements. The remedies are routing and boundaries first; source edits are deferred until benchmarks establish benefit.
"""


def report_authority() -> str:
    return """# 13 — Authority Model

## Proposed precedence

1. System/developer/user request and safety constraints.
2. Repository-local instructions and explicit acceptance criteria.
3. `engineering-framework` for scale classification, requirements, architecture decision, execution graph, and quality target on substantial work.
4. `orchestrate` for conditional delegation/execution mechanics; it cannot redefine requirements or approve its own work.
5. Domain specialists for implementation advice within their boundary.
6. `verification-loop` for claims/evidence/failed claims and regression status.
7. `gauntlet-loop` for independent critique against the frozen bar and `PASS`/`FAIL + repair plan`.
8. `eval-harness` for persistent regression/eval artifacts; it does not replace current-change verification.

## Duplicate `engineering-framework`

The `.agents` copy is the recommended canonical path by current documented user-scope convention. The `.codex` copy remains untouched because this audit is non-destructive and precedence is not externally observable. A future controlled change may disable the duplicate after a runtime smoke test and hash validator prove safe selection.

## Responsibility boundaries

| Capability | Owns | Does not own |
| --- | --- | --- |
| `engineering-framework` | requirements, constraints, architecture, execution graph, quality target | worker implementation, self-approval, indefinite retry |
| `orchestrate` | task graph execution, delegation, parallelism, worker results, unresolved conflicts | requirements, final verdict, arbitrary fan-out |
| `verification-loop` | acceptance claims, checks, evidence, regressions, failed claims | quality-bar redesign, endless repair |
| `gauntlet-loop` | independent criticism, largest gap, bounded assurance decision | builder self-approval, universal use for trivial tasks |
| `tdd-workflow` | test-first tactic when change risk/scope calls for it | mandatory E2E/80% gate for every edit |
| `security-review` | trust boundaries, abuse cases, secret/input/auth review | generic review of harmless copy changes |

## Unknowns to resolve with a future host trace

- exact precedence between `.agents/skills` and `.codex/skills` for same-name paths;
- whether system catalog display includes hidden `review-agent`;
- actual selected-body token counts and implicit invocation decisions.
"""


def report_custom() -> str:
    return """# 14 — Custom Skills Audit

| Skill | Installed source | Repository evidence | Static/behavioral finding | Decision evidence |
| --- | --- | --- | --- | --- |
| `engineering-framework` | `.agents` + `.codex` | non-fork repo, first observed commit `3c351b5`, current `bb4b5a3`; raw content matches both | frozen stdout/stderr: `doctor` 42 PASS/1 WARN/0 FAIL; evals 6 PASS/1 WARN; 216 unit tests PASS | KEEP one canonical, P0 duplicate authority |
| `orchestrate` | `.codex` | non-fork repo, commit `848640d`; raw content matches | useful delegation gate; overlaps native multi-agent and director triggers | KEEP by gate, P0 contract |
| `gauntlet-loop` | `.codex` | non-fork repo, commit `1122176`; raw content matches | strong independent-critique protocol; front matter lacks explicit numeric max iteration | KEEP, P0 stop contract |
| `graphic-creation` | `.codex` | public origin not verified | broad trigger; overlaps imagegen/fal/video | KEEP narrow, P2 |
| `elevenlabs-api` | `.codex` | public origin not verified | provider-specific, backend-safe guidance; no secret values inspected | KEEP explicit, P2 |
| `vps-truth-source` | `.codex` | local lineage to `/home/ricardo/vps-truth`; no remote | high local operational value; absolute path/GBrain assumptions | KEEP explicit, P1 |

## Custom-origin judgment

The three named control-plane projects are **verified non-fork repositories** with earliest observed commits in those repositories. Their Skill `origin_type` remains `UNKNOWN` because non-fork status does not prove that every concept is unprecedented or that the account owner authored every line. Inspiration, derivation, and authorship remain separate claims.

No custom Skill was automatically rated superior to ECC or system capabilities. `engineering-framework` has the strongest direct executable evidence because its own package includes doctor/eval/tests; that evidence still concerns package integrity and deterministic contracts, not universal model improvement.

No original custom Skill was modified during the audit.
"""


def report_gaps() -> str:
    return """# 15 — Capability Gaps

Prioritized by systemic impact, not by the number of missing files.

| Gap | Evidence | Impact | Priority |
| --- | --- | --- | --- |
| Explicit task router/scale classifier | S2/S3/S5 overactivation and composition ambiguity | controls the entire stack’s activation cost | P0 |
| Authority/contract layer | director/orchestrator/verification/gauntlet overlap | prevents contradictory workflows and self-approval | P0 |
| Loop safety controller | gauntlet/orchestrate/verification text relies on bounded retry guidance but lacks one shared state contract | prevents token runaway/repeated identical fixes | P0 |
| Runtime skill-load trace | CLI probe exposes model route self-report but no host selection/load telemetry | blocks causal skill benchmark | P0 |
| Codex-native eval harness | `eval-harness` is Claude-oriented and current stack has no permanent routing suite | future changes cannot be proven consistently | P1 |
| Missing optional dependencies | `brand-voice`, `videodb`, `continuous-learning`, `liquid-glass-design`, `connections-optimizer` references unresolved | partial content/media/context/social workflows | P1 |
| Current provider/tool adapters | Exa/fal/Claude/Claude hooks vary from current Codex tools | portability and execution failures | P1 |
| Performance/observability specialist | no focused installed capability for p95/resource/trace/SLO review | weak non-functional coverage | P2 |
| Database/migration specialist | backend guidance exists but no dedicated migration/invariant capability | data-integrity depth is conditional | P2 |
| Accessibility specialist | frontend/e2e mention UI but no clearly scoped accessibility contract | likely false negatives in UI quality | P2 |
| Brand voice/content source | content-engine references missing `brand-voice` | content quality and consistency | P2 |

The recommended response is not “install everything missing.” First build router/contracts/evals; then benchmark whether a narrow capability earns inclusion.
"""


def report_stack() -> str:
    return """# 16 — Capability Stack V2

```text
CODEX CAPABILITY STACK V2
│
├── CONTROL PLANE
│   ├── engineering-framework (director; scale + requirements + graph)
│   ├── orchestrate (conditional executor)
│   └── context manager (explicit milestones; native context authority)
│
├── ENGINEERING SPECIALISTS
│   ├── api-design
│   ├── backend-patterns
│   ├── frontend-patterns
│   ├── nextjs-turbopack / bun-runtime (version-gated)
│   └── documentation-lookup (current docs when uncertainty exists)
│
├── QUALITY
│   ├── security-review (trust-boundary gated)
│   ├── tdd-workflow (conditional test-first tactic)
│   ├── e2e-testing (critical-flow gated)
│   └── verification-loop (claims + evidence + regression)
│
├── ASSURANCE
│   ├── gauntlet-loop (independent critique + stop)
│   ├── eval-harness (persistent regression suite, Codex-adapted)
│   └── review-agent (internal explicit-only critic)
│
├── RESEARCH
│   ├── openai-docs (OpenAI authority)
│   ├── exa-search / native web (provider choice)
│   ├── deep-research (synthesis)
│   └── market-research (decision framing)
│
├── CREATIVE / MEDIA
│   ├── content-engine → crosspost
│   ├── article-writing / investor-materials / investor-outreach
│   ├── imagegen / graphic-creation
│   ├── video-editing / frontend-slides
│   └── fal-ai-media / elevenlabs-api (provider gated)
│
└── INTEGRATIONS / OPERATIONS
    ├── x-api / claude-api
    ├── plugin-creator / skill-creator / skill-installer
    ├── vps-truth-source (explicit-only local operations)
    └── dmux-workflows (explicit cross-harness)
```

## Design principles

- One director, one executor, one evidence owner, one independent assurance owner.
- Specialists are composable overlays, not a mandatory universal workflow.
- Native tools remain the execution authority; Skills add judgment, contracts, and provider policy.
- Every high-cost loop has a stop state and a handoff artifact.
- `.agents/skills/engineering-framework` is the policy canonical; the identical `.codex` copy is retained pending controlled precedence validation.

Diagram: `diagrams/capability-stack-v2.mmd`.
"""


def report_verdicts(score_data_value: dict[str, Any]) -> str:
    lines = ["# 17 — Skill Verdicts", "", "Verdicts are evidence-weighted. No REMOVE/REPLACE is recommended from aesthetics. `DEMOTE` means narrower/explicit activation or authority repositioning; it does not delete the original.", "", "## Consolidated table", "", "| Skill | Type | Score | Capability Gain | Token Cost | Overlap | Verdict | Priority |", "| ----- | ---- | ----: | --------------: | ---------: | ------: | ------- | -------- |"]
    for s in score_data_value["skills"]:
        lines.append(f"| `{s['skill']}` | {s['type']} | {s['score']} | {s['capability_gain']}/5 | {s['token_cost_words']:,}w | {s['overlap_proxy']:.2f} | {s['verdict']} | {s['priority']} |")
    lines += ["", "## Keep/merge decision table", "", "| Skill | Keep? | Why | Replace With / Merge Into |", "| ----- | ----- | --- | ------------------------- |"]
    merge = {
        "engineering-framework": "Keep `.agents` canonical; do not merge/delete `.codex` before host trace.",
        "orchestrate": "Keep separate; consume director graph.",
        "gauntlet-loop": "Keep separate; consume verification report.",
        "verification-loop": "Keep separate; authoritative evidence layer.",
        "tdd-workflow": "Keep conditional; no merge; remove universal mandate in vNext experiment only.",
        "crosspost": "Keep separate; consume content-engine output.",
        "deep-research": "Keep layered; select Exa/native provider conditionally.",
        "strategic-compact": "Keep explicit; native context management is fallback/authority.",
        "dmux-workflows": "Keep explicit; native multi-agent for Codex path.",
        "everything-claude-code-conventions": "Keep project-scoped or demote; merge no universal rules.",
        "coding-standards": "Keep narrow baseline; specialist skills own domain rules.",
        "graphic-creation": "Keep narrow; imagegen/fal are provider/output overlays.",
        "exa-search": "Keep provider-specific; native web is alternative, not automatic replacement.",
        "eval-harness": "Keep after Codex adaptation; merge reporting contract with verification only at interface level.",
        "content-engine": "Keep as source-content owner; crosspost consumes it.",
    }
    for s in score_data_value["skills"]:
        lines.append(f"| `{s['skill']}` | {s['keep']} | {s['note']} | {merge.get(s['skill'], 'No replacement proposed; retain scoped responsibility.')} |")
    lines += ["", "## Individual evidence ledger", "", "Each verdict is tied to the same five evidence classes. An empty behavioral case list means the Skill was not selected in the five-case probe; it is not evidence of no value."]
    for s in score_data_value["skills"]:
        behavior = ", ".join(s["evidence"]["behavioral_cases"]) or "none observed"
        direct = s["evidence"]["direct_executable"]
        lines.append(f"- `{s['skill']}` — static: inventory `{s['token_cost_lines']} lines/{s['token_cost_words']} words`; behavioral: {behavior}; overlap: `{s['overlap_proxy']:.2f}` cluster `{s['overlap_cluster']}`; cost/benefit: `{s['token_cost_per_capability_point_words']:.1f}` words/gain point, frequency {s['expected_activation_frequency']} inferred; activation: `{s['activation_quality']}`; direct check: {direct}; confidence: **{s['confidence']}**.")
    lines += ["", "## Confidence", "", "High confidence is reserved for filesystem/hash/provenance and engineering package checks. Most value/routing rows are medium or low because the host lacks causal load telemetry and the benchmark sample is intentionally small."]
    return "\n".join(lines)


def report_roadmap() -> str:
    return """# 18 — Priority Roadmap

Prioridade é por impacto sistêmico.

## P0 — CRITICAL

- Establish the authority model: director → conditional orchestrator → specialists → verification → gauntlet/evals.
- Select one `engineering-framework` canonical path and add a duplicate/name/hash validator; preserve both originals until a controlled runtime test proves precedence.
- Define shared contracts and state for verification, orchestration, and gauntlet loops.
- Add scale/risk routing rules so trivial edits bypass heavyweight Skills and large work earns the necessary assurance.
- Add host-load/selection telemetry or an isolated native-only harness; without it, causality cannot be established.

## P1 — HIGH

- Narrow broad descriptions and make implicit activation boundary-aware (`security-review`, `graphic-creation`, `frontend-patterns`, `coding-standards`, `tdd-workflow`).
- Adapt Claude-specific Skills (`eval-harness`, `strategic-compact`, provider instructions) to Codex contracts, preserving originals in vNext experiments.
- Create validators for missing references, runtime-specific paths, absent dependencies, duplicate names, and provider tool schemas.
- Build permanent routing/evaluation scenarios and run 20+ prompt families per release candidate.
- Keep high-value engineering/quality/research Skills, but make TDD/E2E/docs/orchestration conditional overlays.

## P2 — MEDIUM

- Evaluate capability gaps: observability/performance, DB migrations/invariants, accessibility, brand voice, and optional social optimization.
- Decide whether to track ECC upstream per Skill after local-vs-upstream behavioral A/B; prioritize `backend-patterns`, `nextjs-turbopack`, `exa-search`, `tdd-workflow`, and `eval-harness` because observed diffs are behaviorally material.
- Add tool availability/auth preflight for fal, Exa, ElevenLabs, X, and Context7.

## P3 — OPTIONAL

- Normalize descriptions/display names and reduce duplicated prose after contracts exist.
- Add report formatting and provenance refresh automation.
- Revisit project-specific ECC conventions only when a repository explicitly opts in.

## Sequencing and exit gates

P0 is complete only when duplicate authority, route scale, loop states, and evidence contracts are executable in evals. P1 is complete only when route precision/recall and context cost are measured on fixed scenarios. P2 decisions remain open until capability-gap experiments show positive quality/cost benefit.
"""


def report_contracts() -> str:
    return """# 19 — Contracts Between Skills

## Control and execution

`engineering-framework` OUTPUT:

- requirements and non-goals;
- constraints, trust boundaries, and repository rules;
- architecture decision and dependency direction;
- scale/risk classification;
- execution graph with ownership/dependencies;
- acceptance criteria and quality target.

`orchestrate` INPUT:

- execution graph;
- available capabilities and tool constraints;
- dependency/order constraints;
- parallelism justification;
- retry budget and escalation policy.

`orchestrate` OUTPUT:

- executed task results and artifacts;
- task statuses (`PENDING`, `READY`, `RUNNING`, `BLOCKED`, `IMPLEMENTED`, `REVIEW`, `REWORK`, `VERIFIED`, `DONE`, `FAILED`);
- unresolved conflicts and missing evidence;
- retry history and stop reason.

## Quality and assurance

`verification-loop` INPUT:

- implementation/artifact;
- acceptance criteria;
- required checks and baseline;
- allowed environment/tool constraints.

`verification-loop` OUTPUT:

- verified claims;
- failed claims;
- exact commands/results/artifact paths;
- regressions and missing evidence;
- recommendation `PASS`, `CONDITIONAL PASS`, or `FAIL` with confidence.

`gauntlet-loop` INPUT:

- implementation/artifact;
- frozen quality bar;
- verification report;
- independent inspection access;
- resource/iteration budget.

`gauntlet-loop` OUTPUT:

- `PASS`, or `FAIL + actionable repair plan`;
- largest remaining gap first;
- bar IDs, severity, confidence, reproduction;
- stop reason and next largest gap.

`eval-harness` INPUT/OUTPUT:

- input: versioned scenario, fixtures, rubric, expected contract, cost/latency budget;
- output: deterministic/model/human grader results, pass@k/pass^k where justified, regressions, artifact log, and no-go conditions.

## Specialist contract pattern

Every specialist should declare: activation boundary, required inputs, output artifact, tool prerequisites, security constraints, and “not responsible for” boundaries. A missing optional dependency must produce `UNAVAILABLE`/`PARTIAL`, not a fabricated success.
"""


def report_evals() -> str:
    return """# 20 — Eval Strategy

## Permanent layout

```text
evals/
├── engineering/
├── frontend/
├── backend/
├── security/
├── orchestration/
├── verification/
├── research/
└── skill-routing/
```

Each scenario stores prompt, task scale, expected minimal composition, forbidden over-orchestration, required evidence, context budget, tool prerequisites, and grader rubric. Include both positive and negative routing examples.

## Routing regression prompts

| Scenario | Expected minimum | Forbidden by default |
| --- | --- | --- |
| “Change one text label in the UI.” | direct execution | engineering-framework, orchestrate, gauntlet, deep-research |
| “Fix the authentication bug and verify the entire flow.” | security + verification + E2E; TDD conditional | unbounded orchestration; universal 80% mandate |
| “Add a paginated `/api/v1/users` endpoint to an existing Next.js app.” | api + backend + security + verification | full research/media stack |
| “Find current X API pricing and cite authoritative sources.” | one current search provider + source citation | full market/deep research unless scope expands |
| “Prepare a production-ready thorough review of this multi-file change.” | gauntlet + verification; orchestrate only with parallel lanes | security or fan-out without a trust boundary/graph |

## Complexity adaptation

- **SMALL:** direct execution, focused check. No director/orchestrator/gauntlet unless user explicitly requests a review or risk is high.
- **MEDIUM:** selected domain specialist(s) + targeted verification; director optional when cross-domain.
- **LARGE:** director, execution graph, conditional orchestration, specialists, verification, and gauntlet/eval assurance.

## Quality gates

- routing precision/recall against adjudicated minimal composition;
- overactivation count and route word-cost proxy;
- correctness/reliability on fixed fixtures;
- tool-call correctness and provider preflight;
- security boundary coverage;
- repair-loop count, repeated-failure detection, and stop compliance;
- no regression in simple-task latency/cognitive overhead.

The current artifact includes a five-case observation in `data/benchmark-results.json`. It is a starting regression, not a sufficient sample for “state of the art.”
"""


def report_final(stats: dict[str, Any], benchmark: dict[str, Any]) -> str:
    return f"""# 99 — Final Audit

## Gauntlet Result

**Goal**

Produce a forensic, evidence-based audit of the installed Codex capability stack, its overlap/provenance/activation risks, and a bounded architecture/roadmap without modifying original Skills or claiming unsupported superiority.

**Quality Bar**

- AUD-01 inventory: **PASS** — deterministic snapshot of 41 Skill paths / 40 declared names.
- AUD-02 provenance: **CONDITIONAL PASS** — ECC fork/custom-repo relations and hash matches are documented; unknown local sources and shallow-history limits remain.
- AUD-03 benchmark: **CONDITIONAL PASS** — real five-case routing observation plus invalid-control disclosure; causal native-only vs local/upstream/vNext comparison remains unrun.
- AUD-04 overlap: **PASS** — lexical matrix and semantic responsibility clusters documented; no aesthetic removal.
- AUD-05 capability/value: **CONDITIONAL PASS** — coarse index with confidence and direct engineering checks; most rows lack causal per-Skill experiments.
- AUD-06 redesign/contracts/stops: **PASS as recommendation** — V2 stack, authority, contracts, and bounded loop policy are explicit.
- AUD-07 adversarial review: **CONDITIONAL PASS** — independent criticism and measurement limitations are explicitly recorded; final confidence is capped where no independent causal gate exists.

**Rounds**

1. Discover and freeze filesystem/runtime baseline.
2. Validate metadata, duplicates, custom package checks, and instruction risks.
3. Map overlap, dependencies, authority collisions, native redundancy, and context cost.
4. Verify GitHub/source provenance and current upstream drift without updating anything.
5. Run bounded behavioral routing observation and static vNext policy simulation.
6. Produce stack V2, contracts, roadmap, eval strategy, and adversarial limitations.

**Major gaps discovered**

1. No exposed host-load trace, so model self-reported routing is not causal evidence.
2. Director/orchestrator/verification/gauntlet roles overlap without a single machine-readable contract.
3. Duplicate `engineering-framework` paths can shadow future versions.
4. Broad/mandatory instructions create over-orchestration on medium and small tasks.
5. Several Claude/provider assumptions and two missing references create portability debt.

**Major improvements**

The audit artifacts make each claim traceable to a snapshot, hash, command result, route case, source URL, or explicitly labeled inference. They also turn the flat inventory into a layered V2 proposal with authority boundaries and stop conditions. No original source was changed.

**Verification performed**

- inventory collector: 41 paths, 40 declared names, one identical-content group;
- `engineering-framework` doctor on both copies: 42 PASS / 1 WARN / 0 FAIL;
- `engineering-framework` evals: 6 PASS / 1 WARN / 0 FAIL;
- `engineering-framework` unit suite: 216 tests PASS;
- custom public raw content/hash checks: engineering-framework, orchestrate, gauntlet-loop match installed content;
- frozen executable logs/manifests: doctor, evals, and 216-test outputs with command/cwd/exit/hash evidence under `data/executable-evidence/`;
- frozen provenance evidence bundle: raw content hashes/diffs and API responses or preserved rate-limit failures are available under `data/provenance-evidence/`;
- local ECC shallow source comparison: all `.agents` installed bodies match the local source snapshot; current public fork/upstream drift is recorded;
- five-case Codex routing observation; invalid disabled-skill control preserved;
- JSON/CSV/diagram/report validation is run after generation.

- Final Critic: independent read-only adversarial pass returned **CONDITIONAL PASS**. It found and triggered a repair for provenance revalidation and false-precision risk. API metadata remains rate-limited in the frozen capture, so provenance confidence stays **MEDIUM** and the overall result is **CONDITIONAL PASS**.

**Remaining limitations**

The benchmark sample is small and its minimum routes are inferred. Upstream “newer” is not equivalent to “better.” Exact Codex precedence between the two engineering paths and actual per-turn loaded context remain unknown. The frozen GitHub API capture is rate-limited; raw current Skill bodies and hashes are preserved, while repository metadata continues to require an authenticated re-query. The next largest evidence gap is a real native-only/local/upstream/vNext benchmark with host load telemetry.

**Final verdict**

CONDITIONAL PASS

The audit is complete as a forensic baseline and redesign proposal, not as proof that every individual Skill improves model outcomes. The P0 roadmap is the required next work before any update, merge, or removal decision.
"""


def report_provenance(lineage: dict[str, Any]) -> str:
    lines = ["# 02b — Skill Provenance", "", "Observed date: **2026-08-28**. This report separates repository ownership, fork metadata, file equality, upstream drift, and authorship. A repo under `ricardoakinaga-dev` is not treated as proof of personal authorship.", "", "## Skill → repository → upstream", "", "| Skill | Installed From | Ricardo Repo | Upstream | Origin Type | Divergence | Upstream Drift | Confidence |", "| ----- | -------------- | ------------ | -------- | ----------- | ---------- | -------------- | ---------- |"]
    for s in lineage["skills"]:
        repo = s["repository_name"]
        upstream = s["upstream_original"]
        if isinstance(upstream, dict): upstream = upstream["repository"]
        lines.append(f"| `{s['skill']}` | `{s['installed_path']}` | {repo} | {upstream} | {s['origin_type']} | {s['current_repo_vs_installed']} | {s['upstream_drift']} | {s['confidence']} |")
    lines += ["", "## Local vs upstream strategy", "", "| Skill | Local Better? | Upstream Better? | Benchmark Needed? | Recommended Strategy |", "| ----- | ------------- | ---------------- | ----------------- | -------------------- |"]
    for s in lineage["skills"]:
        if s["skill"] in {"engineering-framework", "orchestrate", "gauntlet-loop"}:
            strategy = "MAINTAIN-FORK / independent custom project"
        elif s["repository_name"] == "everything-claude-code":
            strategy = "TRACK-UPSTREAM-WITH-PATCHES; compare behavior before update"
        elif s["origin_type"] == "OFFICIAL":
            strategy = "TRACK-CURRENT-CODEX-BUNDLE"
        else:
            strategy = "MAINTAIN-EXPLICIT until provenance is recovered"
        upstream_better = "CANDIDATE only" if s["upstream_drift"] in {"SIGNIFICANTLY_BEHIND", "SLIGHTLY_BEHIND"} else "UNKNOWN"
        lines.append(f"| `{s['skill']}` | UNKNOWN | {upstream_better} | YES for material drift | {strategy} |")
    lines += ["", "## Findings", "", "- `everything-claude-code` is a verified formal fork of `affaan-m/ECC` (MIT). The installed `.agents` bodies match a shallow local source snapshot at `8bdf88e`; the public Ricardo fork head observed is `1e8c7e7`, and upstream `affaan-m/ECC` head observed is `5eddf1a`. The fork is 508 commits behind upstream by the successful GitHub compare query; this establishes age, not quality.", "- `UNMODIFIED-FORK` in the table is scoped to byte equality with the local shallow fork snapshot. Because that clone has one commit and does not retain fork-point parent history, equality with the corresponding historical upstream blob cannot be proven for every Skill; confidence is therefore not upgraded by the label.", "- The current public fork has no raw `claude-api` path at the checked location, while the installed file matches the older local `.agents` snapshot. This is `CURRENT_PATH_NOT_FOUND`, not proof that the Skill should be removed.", "- Current upstream content contains behaviorally material candidates: backend removes unsafe per-process in-memory rate limiting; Next adds the Next 16 `proxy.ts` naming distinction; Exa documents the currently exposed tool surface; TDD adds plan handoff/runner/RED gates; eval-harness adds product eval guidance. These are update candidates, not automatic recommendations.", "- `engineering-framework`, `orchestrate`, and `gauntlet-loop` are verified non-fork custom repositories with no detected LICENSE metadata. Their Skill origin classification stays `UNKNOWN`; mark attribution/license follow-up `REQUIRES_REVIEW` and do not infer legal conclusions.", "- `skills`, `andrej-karpathy-skills`, and `antigravity-awesome-skills` were investigated as account repositories; no installed Skill hash match was observed. They are not treated as origins.", "- `data/provenance-evidence/manifest.json` freezes raw current-body responses, local/source hashes, and recomputable diff counts. All nine unauthenticated API metadata endpoints were rate-limited with HTTP 403 during this capture; the normalized earlier-query ledger is retained but explicitly not treated as raw payload evidence.", "", "Machine graph: `data/skill-lineage.json`; diagram: `diagrams/skill-lineage.mmd`.", "", f"Sources: [OpenAI Build skills documentation]({OPENAI_SKILLS_DOCS}), [Ricardo ECC fork]({ECC_FORK_URL}), [ECC upstream]({ECC_UPSTREAM_URL}), [custom engineering-framework](https://github.com/ricardoakinaga-dev/engineering-framework), [custom orchestrate](https://github.com/ricardoakinaga-dev/orchestrate), [custom gauntlet-loop](https://github.com/ricardoakinaga-dev/gauntlet-loop)."]
    return "\n".join(lines)


def main() -> None:
    inventory = load_inventory()
    records = canonical_records(inventory)
    missing_scores = sorted(set(records) - set(SCORES))
    if missing_scores:
        raise SystemExit(f"missing score definitions: {missing_scores}")
    stats = root_stats(inventory)
    texts = canonical_skill_texts(records)
    descriptions = {name: record.get("description", "") for name, record in records.items()}
    names, matrix, pairs = overlap_data(texts, descriptions)
    findings = static_findings(records, texts)
    benchmark = benchmark_data(records)
    scores = score_data(records, pairs, benchmark)
    graph = capability_graph()
    lineage = provenance(records)
    lineage_full = lineage_graph(lineage)

    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "diagrams").mkdir(exist_ok=True)
    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "experiments").mkdir(exist_ok=True)

    (ROOT / "data/skill-scores.json").write_text(json.dumps(scores, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (ROOT / "data/benchmark-results.json").write_text(json.dumps(benchmark, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (ROOT / "data/capability-graph.json").write_text(json.dumps(graph, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (ROOT / "data/skill-lineage.json").write_text(json.dumps(lineage_full, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    with (ROOT / "data/skill-overlap-matrix.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["skill", *names])
        for name, row in zip(names, matrix): writer.writerow([name, *row])

    write_text(ROOT / "diagrams/current-stack.mmd", mermaid_current(inventory, records))
    write_text(ROOT / "diagrams/dependency-graph.mmd", mermaid_dependency(graph))
    write_text(ROOT / "diagrams/capability-stack-v2.mmd", mermaid_v2())
    write_text(ROOT / "diagrams/execution-flow.mmd", mermaid_execution())
    write_text(ROOT / "diagrams/skill-lineage.mmd", """flowchart TB
  U[affaan-m/ECC\nupstream] --> F[ricardoakinaga-dev/everything-claude-code\nformal fork]
  F --> S[local shallow snapshot\n8bdf88e]
  S --> I[installed .agents Skills\nexact body hashes]
  C1[ricardoakinaga-dev/engineering-framework\nnon-fork custom] --> I1[installed engineering-framework\n.agents + .codex]
  C2[ricardoakinaga-dev/orchestrate\nnon-fork custom] --> I2[installed orchestrate]
  C3[ricardoakinaga-dev/gauntlet-loop\nnon-fork custom] --> I3[installed gauntlet-loop]
  X[unknown/local source] -.-> U1[elevenlabs-api / graphic-creation]
  V[local /home/ricardo/vps-truth\nno remote] -. likely lineage .-> I4[vps-truth-source]
""")

    write_text(ROOT / "reports/00-executive-summary.md", f"""# 00 — Executive Summary

## Resultado

A auditoria forense encontrou **41 caminhos de `SKILL.md`, 40 nomes declarados e 39 nomes visíveis**, com uma duplicação byte-identical de `engineering-framework`. O stack tem capabilities reais e úteis, mas a arquitetura atual é uma superfície plana: control plane, especialistas, qualidade, providers e loops podem ser ativados pelo mesmo tipo de linguagem ampla.

O veredicto global é **CONDITIONAL PASS**: há evidência suficiente para um baseline, redesign arquitetural e roadmap; ainda não há um benchmark causal grande o bastante para afirmar que cada Skill melhora o Codex, nem para autorizar atualização/remoção automática.

## Evidência mais forte

- Inventário/hash determinístico: **VERIFIED**.
- `engineering-framework`: ambos os arquivos são idênticos; doctor **42 PASS / 1 WARN / 0 FAIL**, evals **6 PASS / 1 WARN / 0 FAIL**, suíte unitária **216 PASS**.
- Provenance: `.agents` coincide com snapshot local do fork ECC; três custom control-plane repos são não-forks com raw content instalado verificável.
- Roteamento real observado: S1 não ativou Skill; S4 escolheu somente Exa; S2/S3/S5 exibiram sinais de composição excessiva ou autoridade ambígua.
- Upstream drift: ECC upstream atual avançou **508 commits** além do fork público observado; isso é idade, não superioridade.

## P0

1. Fixar autoridade: director → orchestrator condicional → specialists → verification → gauntlet/evals.
2. Escolher um caminho canônico para `engineering-framework` e validar shadowing, mantendo originais intactos.
3. Criar contratos e stop conditions compartilhados para loops.
4. Criar um router por escala/risco e telemetria real de seleção/load.

## Decisões que não foram tomadas

Nenhuma Skill original foi apagada, sobrescrita, atualizada ou substituída. Nenhuma relação de autoria pessoal foi inferida a partir do owner GitHub. Nenhum upstream foi mesclado.

## Artefatos

O índice completo está em [`09-skill-value-index.md`](09-skill-value-index.md), os veredictos em [`17-skill-verdicts.md`](17-skill-verdicts.md), o roadmap em [`18-priority-roadmap.md`](18-priority-roadmap.md), a provenance em [`02b-skill-provenance.md`](02b-skill-provenance.md), e os dados em `data/`.
""")
    write_text(ROOT / "reports/01-skill-inventory.md", report_inventory(stats, inventory))
    write_text(ROOT / "reports/02-functional-classification.md", report_functional(records))
    write_text(ROOT / "reports/02b-skill-provenance.md", report_provenance(lineage))
    write_text(ROOT / "reports/03-static-audit.md", report_static(stats, findings, records))
    write_text(ROOT / "reports/04-overlap-analysis.md", report_overlap(pairs))
    write_text(ROOT / "reports/05-dependency-graph.md", report_dependency())
    write_text(ROOT / "reports/06-benchmark-methodology.md", report_benchmark_method())
    write_text(ROOT / "reports/07-benchmark-results.md", report_benchmark_results(benchmark))
    write_text(ROOT / "reports/08-capability-gain.md", report_capability_gain(scores))
    write_text(ROOT / "reports/09-skill-value-index.md", report_value_index(scores, records))
    write_text(ROOT / "reports/10-native-redundancy.md", report_native(records))
    write_text(ROOT / "reports/11-context-pollution.md", report_context(stats, records))
    write_text(ROOT / "reports/12-instruction-collisions.md", report_collisions())
    write_text(ROOT / "reports/13-authority-model.md", report_authority())
    write_text(ROOT / "reports/14-custom-skills-audit.md", report_custom())
    write_text(ROOT / "reports/15-capability-gaps.md", report_gaps())
    write_text(ROOT / "reports/16-capability-stack-v2.md", report_stack())
    write_text(ROOT / "reports/17-skill-verdicts.md", report_verdicts(scores))
    write_text(ROOT / "reports/18-priority-roadmap.md", report_roadmap())
    write_text(ROOT / "reports/19-contracts.md", report_contracts())
    write_text(ROOT / "reports/20-eval-strategy.md", report_evals())
    write_text(ROOT / "reports/99-final-audit.md", report_final(stats, benchmark))

    # Experiments are proposals only. They do not enter any installed root.
    write_text(ROOT / "experiments/engineering-framework-vNext/SKILL.md", """---
name: engineering-framework-vnext
description: Use for substantial, cross-domain, risky, or multi-file work when requirements, constraints, architecture, an execution graph, and a quality target must be made explicit. Skip for a trivial isolated edit unless the user asks for a formal plan.
---

# Engineering Framework vNext (experiment only)

Input: user outcome, repository rules, risk signals, and available capabilities.

Output: requirements; non-goals; scale/risk; architecture decision; execution graph; acceptance criteria; quality target; unresolved assumptions.

Boundary: this Skill is a director. It does not implement worker tasks, force TDD/E2E, delegate by default, or issue the final assurance verdict.

Stop: hand off the graph to `orchestrate` only when independent lanes and bounded retry budgets are justified.
""")
    write_text(ROOT / "experiments/tdd-workflow-vNext/SKILL.md", """---
name: tdd-workflow-vnext
description: Use when a change needs test-first development because it adds behavior, fixes a reproducible bug, changes a public contract, or carries meaningful regression risk. Do not require a full unit/integration/E2E matrix for a trivial edit; select the smallest credible test level.
---

# TDD Workflow vNext (experiment only)

Input: acceptance criteria, public boundary, risk, repository test runner, and optional plan.

Output: test target; RED evidence; minimal implementation; GREEN evidence; focused regression; coverage result when the project defines a meaningful threshold.

Boundary: tests are evidence, not a universal process tax. E2E/security/integration overlays are selected by boundary and risk.
""")
    write_text(ROOT / "experiments/verification-loop-vNext/SKILL.md", """---
name: verification-loop-vnext
description: Use after an implementation or artifact exists when acceptance claims need exact checks, evidence, regression status, and a bounded decision. Do not start an open-ended repair loop for a one-line isolated edit without a relevant check.
---

# Verification Loop vNext (experiment only)

Input: artifact, acceptance criteria, baseline, required checks, and resource budget.

Output: verified claims; failed claims; exact commands/results; regressions; missing evidence; PASS, CONDITIONAL PASS, or FAIL with confidence.

Stop: after two unchanged hypotheses, repeated failure, or exhausted budget, escalate with the evidence instead of retrying identically.
""")

    # Permanent regression suite scaffolding. These are audit fixtures and
    # contracts, not an instruction to activate every Skill for every prompt.
    write_text(ROOT / "evals/README.md", """# Capability Stack Regression Evals

This suite is intentionally outside all installed Skill roots. It is the
permanent regression surface proposed by the audit.

- `skill-routing/scenarios.json`: small/medium/large routing cases, expected
  minimum composition, forbidden over-orchestration, and context budget.
- `engineering/`, `frontend/`, `backend/`, `security/`, `orchestration/`,
  `verification/`, and `research/`: extension points for executable fixtures.

Required per-run fields: runtime/model/config, selected Skills, loaded-body
tokens when available, tool calls, latency, correctness grade, repair loops,
stop reason, and evidence artifacts. A route-only self-report is not causal
host-load evidence.
""")
    scenarios = []
    for case in routing_cases():
        scenarios.append({
            "id": case["id"],
            "scale": case["scale"],
            "prompt": case["prompt"],
            "expected_minimal_skills": case["gold_minimal"],
            "forbidden_by_default": (["engineering-framework", "orchestrate", "gauntlet-loop", "deep-research"] if case["id"] == "S1" else (["tdd-workflow"] if case["id"] in {"S2", "S3"} else (["orchestrate", "security-review"] if case["id"] == "S5" else []))),
            "evidence_status": case["gold_status"],
            "context_budget_words": 3500 if case["scale"] == "SMALL" else (8000 if case["scale"] == "MEDIUM" else 14000),
        })
    (ROOT / "evals/skill-routing").mkdir(parents=True, exist_ok=True)
    (ROOT / "evals/skill-routing/scenarios.json").write_text(json.dumps({"schema_version": "1.0", "scenarios": scenarios}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for folder in ["engineering", "frontend", "backend", "security", "orchestration", "verification", "research"]:
        write_text(ROOT / f"evals/{folder}/README.md", f"""# {folder.title()} evals

Add fixed fixtures and executable checks for the `{folder}` capability family.
Keep scenarios task-shaped, version them, and record correctness, reliability,
tool use, context cost, and stop behavior. Do not use README prose as evidence.
""")

    print(json.dumps({"reports": len(list((ROOT / "reports").glob("*.md"))), "skills": len(records), "overlap_pairs": len(pairs), "benchmark_cases": len(benchmark["cases"]), "workspace": str(ROOT)}, indent=2))


if __name__ == "__main__":
    main()
