# 14 — Custom Skills Audit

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
