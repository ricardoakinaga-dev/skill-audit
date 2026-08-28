# 10 — Native Redundancy

Native availability was inspected from `codex features list`, the live tool surface, and `codex mcp list`. This section compares direct capability with policy/context value. “Redundant” means overlapping mechanism, not zero incremental value.

| Native capability | Overlapping Skills | Native can replace direct mechanism? | Remaining Skill value |
| --- | --- | --- | --- |
| `multi_agent` | `orchestrate`, `dmux-workflows` | YES for basic agent spawning; dmux remains cross-harness-specific | delegation gate, task graph, ownership, bounded retries |
| `apply_patch` / unified exec | engineering/orchestration workflows | YES for mechanics | planning, contracts, evidence, scale routing |
| web search | `exa-search`, `deep-research`, `market-research` | YES for basic current lookup | provider policy, synthesis, source-quality rubric |
| Context7 MCP | `documentation-lookup` | YES for direct lookup | selection discipline and current-docs workflow |
| Playwright MCP | `e2e-testing` | YES for browser actions | POM, test design, CI/artifact/flakiness discipline |
| image generation | `imagegen`, `graphic-creation`, `fal-ai-media` | YES for native image generation in eligible tasks | editing workflow, output specification, provider-specific media routes |
| context/compaction support | `strategic-compact` | PARTIAL/UNKNOWN equivalence | milestone discipline; current Skill has Claude lifecycle assumptions |
| system Skill lifecycle | `skill-creator`, `skill-installer`, `plugin-creator` | PARTIAL | packaging, authoring, install and manifest contracts |

## Conclusions

- Keep high-value policy layers when they make native operations safer, more composable, or more verifiable.
- Demote cross-harness and context-management Skills from implicit defaults when the native surface already covers the operation.
- Do not call native overlap a reason to remove a Skill without a task benchmark measuring correctness, tool use, and overhead.
