# 15 — Capability Gaps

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
