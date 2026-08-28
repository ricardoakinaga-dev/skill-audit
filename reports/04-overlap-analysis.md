# 04 — Overlap Analysis

## Method

A standard-library TF-IDF cosine comparison of canonical `SKILL.md` bodies was combined with description-token Jaccard (70/30). This is a lexical proxy. It detects shared vocabulary and likely review boundaries; it does not prove semantic equivalence or justify removal by itself.

## Highest lexical pairs

| Rank | Pair | Proxy | Interpretation |
| ---: | --- | ---: | --- |
| 1 | `content-engine` ↔ `crosspost` | 0.314 | lexical-proxy; inspect contract before any merge |
| 2 | `article-writing` ↔ `content-engine` | 0.230 | lexical-proxy; inspect contract before any merge |
| 3 | `deep-research` ↔ `exa-search` | 0.227 | lexical-proxy; inspect contract before any merge |
| 4 | `engineering-framework` ↔ `gauntlet-loop` | 0.226 | lexical-proxy; inspect contract before any merge |
| 5 | `fal-ai-media` ↔ `video-editing` | 0.211 | lexical-proxy; inspect contract before any merge |
| 6 | `coding-standards` ↔ `frontend-patterns` | 0.209 | lexical-proxy; inspect contract before any merge |
| 7 | `e2e-testing` ↔ `tdd-workflow` | 0.204 | lexical-proxy; inspect contract before any merge |
| 8 | `backend-patterns` ↔ `coding-standards` | 0.195 | lexical-proxy; inspect contract before any merge |
| 9 | `engineering-framework` ↔ `orchestrate` | 0.194 | lexical-proxy; inspect contract before any merge |
| 10 | `api-design` ↔ `backend-patterns` | 0.182 | lexical-proxy; inspect contract before any merge |
| 11 | `graphic-creation` ↔ `imagegen` | 0.180 | lexical-proxy; inspect contract before any merge |
| 12 | `backend-patterns` ↔ `security-review` | 0.177 | lexical-proxy; inspect contract before any merge |
| 13 | `coding-standards` ↔ `tdd-workflow` | 0.173 | lexical-proxy; inspect contract before any merge |
| 14 | `backend-patterns` ↔ `frontend-patterns` | 0.172 | lexical-proxy; inspect contract before any merge |
| 15 | `eval-harness` ↔ `verification-loop` | 0.161 | lexical-proxy; inspect contract before any merge |
| 16 | `gauntlet-loop` ↔ `orchestrate` | 0.158 | lexical-proxy; inspect contract before any merge |
| 17 | `imagegen` ↔ `skill-creator` | 0.148 | lexical-proxy; inspect contract before any merge |
| 18 | `deep-research` ↔ `market-research` | 0.145 | lexical-proxy; inspect contract before any merge |

## Semantic clusters

1. **API/backend/security/TDD/verification:** shared validation, errors, tests, and gates. Keep separate by responsibility: contract, implementation, security abuse cases, test-first process, and evidence.
2. **Engineering director/orchestration/gauntlet/verification:** the highest systemic collision surface. Director owns intent and quality target; orchestrator executes; verification reports evidence; gauntlet critiques and stops.
3. **Frontend/Next/Bun/documentation:** version/runtime guidance is valuable but should be version-gated and selected only when the project uses that stack.
4. **Deep research/Exa/market research/documentation:** provider vs synthesis vs business decision framing. Compose rather than load all by default.
5. **Content/article/crosspost/investor/outreach/X:** source content, long-form artifact, platform adaptation, investor artifact, investor message, and API distribution are distinct but currently share trigger vocabulary.
6. **Graphic/imagegen/fal/video/slides/ElevenLabs:** media deliverables and providers overlap heavily; route on the exact output format and authorized provider.

## Decision rule

Overlap is a merge candidate only when a controlled behavioral benchmark shows equivalent capability, lower cost, and no lost boundary. Current evidence supports narrowing/contracting several Skills, not blanket deletion or replacement.
