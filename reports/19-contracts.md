# 19 — Contracts Between Skills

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
