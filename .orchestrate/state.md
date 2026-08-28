# Forensic Skill Audit Checkpoint

## Goal

Produce an evidence-backed audit of the Skills visible to the current Codex
installation, including static structure, provenance, controlled benchmarks,
overlap/collision analysis, capability redesign, contracts, stop conditions,
eval strategy, and an adversarial final review. Preserve every original Skill.

## Authorization boundary

- Audit workspace: `/home/ricardo/Área de trabalho/skill-audit`.
- Original Skill roots are read-only: `/home/ricardo/.codex/skills` and
  `/home/ricardo/.agents/skills`.
- No Skill/config delete, overwrite, merge, rebase, pull, push, deployment, or
  external publication.
- Reports may contain redacted metadata and public source links; never copy
  credentials or raw auth/config values.

## Frozen acceptance criteria

| ID | Criterion | Evidence method | Required |
| --- | --- | --- | --- |
| AUD-01 | All directly discoverable Skill paths are inventoried with hashes, metrics, and timestamps. | `data/skills-inventory.json` plus rerunnable collector | yes |
| AUD-02 | Every material verdict cites static, behavioral, benchmark, overlap, or cost/benefit evidence; opinion alone cannot emit REMOVE/REPLACE. | Reports and `data/skill-scores.json` | yes |
| AUD-03 | Duplicate `engineering-framework` copies are compared byte-for-byte and their precedence/shadowing risk is documented without deletion. | Inventory, provenance report, collision report | yes |
| AUD-04 | Provenance claims distinguish VERIFIED, LIKELY, and UNKNOWN and compare installed/local/upstream versions where feasible. | `reports/02b-skill-provenance.md`, `data/skill-lineage.json` | yes |
| AUD-05 | Benchmark design covers baseline/current stack/V2 and small/medium/large routing, with measured limitations explicitly reported. | `reports/06-benchmark-methodology.md`, `reports/07-benchmark-results.md`, `data/benchmark-results.json` | yes |
| AUD-06 | Final stack V2, contracts, stop conditions, roadmap, eval suite, and consolidated tables are present and traceable to evidence. | Required reports and diagrams | yes |
| AUD-07 | Final report includes adversarial review, confidence per major conclusion, unresolved unknowns, and one safe next action. | `reports/99-final-audit.md` | yes |

## Baseline

- Observation started: 2026-08-28 (America/Sao_Paulo), exact UTC timestamp in
  `data/skills-inventory.json`.
- Workspace was empty and not a Git repository at discovery.
- Codex CLI observed: `codex-cli 0.150.1`.
- Inventory currently records 41 Skill paths, 40 unique declared names, and one
  byte-identical duplicate pair (`engineering-framework`).
- Initial three Spark scouts failed before execution due a model usage limit;
  two Codex scouts were reissued and completed read-only passes. A reviewer
  role also failed because its forced model is unsupported; a default-model
  adversarial reviewer completed with CONDITIONAL PASS.

## Current stage

Artifact generation and validation complete. The provenance evidence bundle
contains raw current-body responses, local/source hashes, recomputable diffs,
and preserved HTTP 403/404 outcomes. Four engineering-framework executable
checks now also have frozen stdout/stderr/hash manifests. Two independent
read-only adversarial passes returned CONDITIONAL PASS. The final audit remains
CONDITIONAL PASS: the metadata API capture was rate-limited and causal
host-load telemetry is not available.

## Evidence limitations

- The runtime's exact Skill ranking/tie-break and per-prompt load trace are not
  exposed by local filesystem inspection.
- The five-case model-following probe is an observed self-report, not a causal
  host-load benchmark; its minimum route labels are inferred.
- Unauthenticated GitHub API metadata was rate-limited during the frozen
  evidence capture. Raw content is available; repository metadata requires a
  future authenticated re-query before any update decision.
