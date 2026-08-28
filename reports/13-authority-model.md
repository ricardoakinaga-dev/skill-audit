# 13 — Authority Model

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
