# 06 — Benchmark Methodology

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
