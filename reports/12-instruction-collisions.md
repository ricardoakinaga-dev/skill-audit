# 12 — Instruction Collisions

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
