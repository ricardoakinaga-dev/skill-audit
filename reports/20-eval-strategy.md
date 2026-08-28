# 20 — Eval Strategy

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
