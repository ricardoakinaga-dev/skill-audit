# 02 — Functional Classification

Classificação por capability primária. Uma Skill pode participar de mais de uma composição, mas recebe uma responsabilidade principal para reduzir ambiguidades.

| Capability plane | Skills |
| --- | --- |
| Control plane | `dmux-workflows`, `engineering-framework`, `orchestrate`, `plugin-creator`, `skill-creator`, `skill-installer`, `strategic-compact` |
| Engineering | `api-design`, `backend-patterns`, `bun-runtime`, `frontend-patterns`, `nextjs-turbopack` |
| Quality | `coding-standards`, `e2e-testing`, `everything-claude-code-conventions`, `review-agent`, `security-review`, `tdd-workflow`, `verification-loop` |
| Assurance | `eval-harness`, `gauntlet-loop` |
| Research | `deep-research`, `documentation-lookup`, `exa-search`, `market-research`, `openai-docs` |
| Creative/media/content | `article-writing`, `content-engine`, `crosspost`, `fal-ai-media`, `frontend-slides`, `graphic-creation`, `imagegen`, `video-editing` |
| Business | `investor-materials`, `investor-outreach` |
| Integrations | `claude-api`, `elevenlabs-api`, `x-api` |
| Operations | `vps-truth-source` |

## Reading the classification

`engineering-framework` is the director/requirements authority. `orchestrate` is an execution mechanism and may be skipped. `verification-loop` owns evidence collection; `gauntlet-loop` owns independent critique and a bounded assurance decision. TDD, security, E2E, and research/media Skills are specialists selected by task boundary.

The classification intentionally separates provider Skills (`exa-search`, `fal-ai-media`, `claude-api`) from synthesis or workflow Skills. This prevents a provider from becoming an implicit general-purpose research or implementation loop.
