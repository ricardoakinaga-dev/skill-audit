# 07 — Benchmark Results

## Observed routing probe

| Case | Scale observed | Selected Skills | Precision vs inferred minimum | Recall | Word-cost proxy |
| --- | --- | --- | ---: | ---: | ---: |
| S1 | trivial | — | 1.0 | 1.0 | 0 |
| S2 | large | `engineering-framework`, `tdd-workflow`, `security-review`, `e2e-testing` | 0.5 | 0.7 | 5,278 |
| S3 | medium | `documentation-lookup`, `api-design`, `backend-patterns`, `tdd-workflow`, `security-review` | 0.6 | 0.8 | 6,928 |
| S4 | focused_research | `exa-search` | 1.0 | 1.0 | 667 |
| S5 | large_iterative | `gauntlet-loop`, `orchestrate`, `security-review` | 0.3 | 0.5 | 3,655 |

Macro precision: **0.7**; macro recall: **0.8**; overactivations: **6**; misses: **3**. These are coarse indicators from n=5, not stable estimates.

Observed positives:

- S1 correctly stayed direct with no Skill selection.
- S4 selected the single provider route expected for a focused current lookup.
- S2 added TDD and the director to a security/E2E task; this is the clearest over-orchestration/over-process signal in the small sample.
- S3 added documentation lookup and TDD, while omitting the explicit verification-loop route; this indicates composition ambiguity.
- S5 selected gauntlet plus orchestration and security; orchestration is conditional on independent lanes, and security needs a security boundary to be justified.

## vNext static policy simulation

The proposed vNext minimal routes reduce the word-cost proxy from **16,528** to **10,582** (36.0% reduction) while matching the lead-inferred route contract. This is a **static contract simulation**, not a model benchmark and not proof of improvement.

## Baseline status

A valid native-only causal baseline was not obtained. The disabled-path run was invalid because self-reported names were not a host-load trace. Therefore the audit supports routing hypotheses and a benchmark design, not a claim that the current stack causally improves quality by the percentages above.

Machine data: `data/benchmark-results.json`.
