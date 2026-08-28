# Capability Stack Regression Evals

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
