# 17 — Skill Verdicts

Verdicts are evidence-weighted. No REMOVE/REPLACE is recommended from aesthetics. `DEMOTE` means narrower/explicit activation or authority repositioning; it does not delete the original.

## Consolidated table

| Skill | Type | Score | Capability Gain | Token Cost | Overlap | Verdict | Priority |
| ----- | ---- | ----: | --------------: | ---------: | ------: | ------- | -------- |
| `api-design` | engineering/api | 85 | 4/5 | 1,614w | 0.18 | KEEP | P1 |
| `article-writing` | creative/content | 66 | 3/5 | 448w | 0.10 | KEEP-CONDITIONAL | P2 |
| `backend-patterns` | engineering/backend | 86 | 5/5 | 1,654w | 0.24 | KEEP | P1 |
| `bun-runtime` | engineering/runtime | 60 | 2/5 | 386w | 0.09 | KEEP-CONDITIONAL | P2 |
| `claude-api` | integration/provider | 58 | 3/5 | 930w | 0.04 | KEEP-EXPLICIT | P2 |
| `coding-standards` | quality/standards | 68 | 3/5 | 1,698w | 0.22 | KEEP-NARROW | P1 |
| `content-engine` | creative/content | 75 | 4/5 | 695w | 0.33 | KEEP | P2 |
| `crosspost` | creative/distribution | 74 | 3/5 | 570w | 0.30 | KEEP-SEPARATE | P2 |
| `deep-research` | research/synthesis | 82 | 4/5 | 669w | 0.17 | KEEP-LAYERED | P1 |
| `dmux-workflows` | control/cross-harness | 50 | 2/5 | 726w | 0.08 | DEMOTE-CROSS-HARNESS | P2 |
| `documentation-lookup` | research/documentation | 80 | 4/5 | 718w | 0.16 | KEEP | P1 |
| `e2e-testing` | quality/e2e | 82 | 4/5 | 817w | 0.20 | KEEP | P1 |
| `elevenlabs-api` | integration/audio-provider | 63 | 3/5 | 340w | 0.10 | KEEP-EXPLICIT | P2 |
| `engineering-framework` | control/director | 90 | 5/5 | 1,519w | 0.30 | KEEP-CANONICAL | P0 |
| `eval-harness` | assurance/evals | 73 | 4/5 | 795w | 0.16 | KEEP-CONDITIONAL | P1 |
| `everything-claude-code-conventions` | quality/legacy-conventions | 42 | 2/5 | 1,452w | 0.15 | DEMOTE-SCOPE | P3 |
| `exa-search` | research/provider | 76 | 4/5 | 667w | 0.22 | KEEP-CONDITIONAL | P1 |
| `fal-ai-media` | creative/media/provider | 66 | 3/5 | 914w | 0.21 | KEEP-CONDITIONAL | P2 |
| `frontend-patterns` | engineering/frontend | 84 | 5/5 | 1,602w | 0.21 | KEEP | P1 |
| `frontend-slides` | creative/presentations | 67 | 3/5 | 986w | 0.09 | KEEP-EXPLICIT | P2 |
| `gauntlet-loop` | assurance/independent-critique | 86 | 5/5 | 1,289w | 0.31 | KEEP-CONDITIONAL | P0 |
| `graphic-creation` | creative/graphics | 72 | 4/5 | 479w | 0.18 | KEEP-NARROW | P2 |
| `imagegen` | creative/media/system | 80 | 4/5 | 2,761w | 0.20 | KEEP-SYSTEM | P1 |
| `investor-materials` | business/creative | 66 | 3/5 | 429w | 0.12 | KEEP-CONDITIONAL | P2 |
| `investor-outreach` | business/content | 65 | 3/5 | 441w | 0.12 | KEEP-CONDITIONAL | P2 |
| `market-research` | research/business | 72 | 3/5 | 330w | 0.16 | KEEP-LAYERED | P2 |
| `nextjs-turbopack` | engineering/runtime | 70 | 3/5 | 330w | 0.18 | KEEP-CONDITIONAL | P2 |
| `openai-docs` | research/provider-docs/system | 88 | 4/5 | 701w | 0.11 | KEEP-SYSTEM | P1 |
| `orchestrate` | control/orchestration | 82 | 4/5 | 685w | 0.27 | KEEP-BY-GATE | P0 |
| `plugin-creator` | control/integration | 72 | 3/5 | 1,451w | 0.14 | KEEP-SYSTEM | P2 |
| `review-agent` | quality/internal | 78 | 4/5 | 418w | 0.11 | KEEP-INTERNAL | P1 |
| `security-review` | quality/security | 88 | 5/5 | 1,681w | 0.23 | KEEP | P0 |
| `skill-creator` | control/skill-authoring | 79 | 4/5 | 2,069w | 0.14 | KEEP-SYSTEM | P1 |
| `skill-installer` | control/installation | 70 | 3/5 | 443w | 0.08 | KEEP-SYSTEM | P2 |
| `strategic-compact` | control/context | 58 | 2/5 | 573w | 0.11 | DEMOTE-EXPLICIT | P2 |
| `tdd-workflow` | quality/testing | 78 | 4/5 | 1,261w | 0.22 | KEEP-CONDITIONAL | P1 |
| `verification-loop` | quality/verification | 84 | 5/5 | 393w | 0.17 | KEEP-CANONICAL-QUALITY | P0 |
| `video-editing` | creative/media | 68 | 3/5 | 1,334w | 0.20 | KEEP-EXPLICIT | P2 |
| `vps-truth-source` | operations/infrastructure | 78 | 4/5 | 366w | 0.00 | KEEP-EXPLICIT | P1 |
| `x-api` | integration/social | 68 | 3/5 | 727w | 0.14 | KEEP-CONDITIONAL | P2 |

## Keep/merge decision table

| Skill | Keep? | Why | Replace With / Merge Into |
| ----- | ----- | --- | ------------------------- |
| `api-design` | YES | Clear HTTP-contract scope; overlaps backend on API examples, but the contract boundary is distinct. | No replacement proposed; retain scoped responsibility. |
| `article-writing` | YES | Useful for long-form voice and structure; keep separate from platform distribution. | No replacement proposed; retain scoped responsibility. |
| `backend-patterns` | YES | High practical value for server/data boundaries; overlap with api-design/security is complementary, not equivalence. | No replacement proposed; retain scoped responsibility. |
| `bun-runtime` | YES | Specific runtime guidance; only load when Bun or package-manager/runtime migration is in scope. | No replacement proposed; retain scoped responsibility. |
| `claude-api` | YES | Useful for Anthropic API work, but portability and provider-specific assumptions limit implicit activation. | No replacement proposed; retain scoped responsibility. |
| `coding-standards` | YES | Helpful baseline, but immutability and review language duplicates project rules and specialist skills. | Keep narrow baseline; specialist skills own domain rules. |
| `content-engine` | YES | Strong source-content system; crosspost should consume it rather than duplicate it. | Keep as source-content owner; crosspost consumes it. |
| `crosspost` | YES | Distribution constraints are distinct from content ideation; explicit dependency on content-engine is valuable. | Keep separate; consume content-engine output. |
| `deep-research` | YES | Synthesis and evidence protocol; should select a search provider rather than compete with Exa/native web. | Keep layered; select Exa/native provider conditionally. |
| `dmux-workflows` | CONDITIONAL | tmux and external-harness workflow; native multi-agent capability reduces default need. | Keep explicit; native multi-agent for Codex path. |
| `documentation-lookup` | YES | Provider-selection and current-docs guidance; Context7 is the direct dependency. | No replacement proposed; retain scoped responsibility. |
| `e2e-testing` | YES | Concrete Playwright patterns; must be selected by user-flow scope, not every code change. | No replacement proposed; retain scoped responsibility. |
| `elevenlabs-api` | YES | Useful backend-safe ElevenLabs integration guidance; provider/key prerequisites make implicit activation inappropriate. | No replacement proposed; retain scoped responsibility. |
| `engineering-framework` | YES-ONE-CANONICAL | Highest systemic value and deterministic package evidence; one canonical installation is required. | Keep `.agents` canonical; do not merge/delete `.codex` before host trace. |
| `eval-harness` | YES | Valuable regression discipline, but current instructions target Claude Code paths and need Codex contracts. | Keep after Codex adaptation; merge reporting contract with verification only at interface level. |
| `everything-claude-code-conventions` | CONDITIONAL | Repo-specific ECC conventions are not a universal quality layer; activate only inside that project. | Keep project-scoped or demote; merge no universal rules. |
| `exa-search` | YES | Useful provider specialization; installed instructions mention tool modes that differ from the observed MCP surface and current upstream. | Keep provider-specific; native web is alternative, not automatic replacement. |
| `fal-ai-media` | YES | High value only when fal.ai is authorized and available; MCP/API prerequisites must be explicit. | No replacement proposed; retain scoped responsibility. |
| `frontend-patterns` | YES | High-value UI architecture guidance; large body and broad React/Next trigger require scope gating. | No replacement proposed; retain scoped responsibility. |
| `frontend-slides` | YES | Distinct deliverable and workflow; activate only for HTML presentations or PPTX conversion. | No replacement proposed; retain scoped responsibility. |
| `gauntlet-loop` | YES | Strong independent-critique and stop protocol; should be reserved for high-bar review, not every change. | Keep separate; consume verification report. |
| `graphic-creation` | YES | Useful visual-quality workflow; broad “any graphic” trigger can compete with imagegen and media providers. | Keep narrow; imagegen/fal are provider/output overlays. |
| `imagegen` | YES | System-native image generation/editing guidance; direct native tool overlap is intentional but should not cause duplicate workflows. | No replacement proposed; retain scoped responsibility. |
| `investor-materials` | YES | Distinct artifacts and consistency constraints; keep separate from outreach. | No replacement proposed; retain scoped responsibility. |
| `investor-outreach` | YES | Message-level investor work; should compose with market research and materials instead of activating alone for lists. | No replacement proposed; retain scoped responsibility. |
| `market-research` | YES | Decision-oriented synthesis distinct from provider search; source attribution is valuable. | No replacement proposed; retain scoped responsibility. |
| `nextjs-turbopack` | YES | Useful current-version guidance; upstream adds the Next 16 proxy.ts distinction, so drift matters. | No replacement proposed; retain scoped responsibility. |
| `openai-docs` | YES | Authoritative product-docs routing; should be preferred for OpenAI product questions. | No replacement proposed; retain scoped responsibility. |
| `orchestrate` | YES | Useful delegation/parallelism policy; cannot own requirements, architecture, or final quality verdict. | Keep separate; consume director graph. |
| `plugin-creator` | YES | Scoped plugin scaffolding capability; overlaps skill-creator only at packaging boundaries. | No replacement proposed; retain scoped responsibility. |
| `review-agent` | YES-INTERNAL | System internal review surface; hidden from implicit routing by its metadata and should not be treated as a user-facing Skill. | No replacement proposed; retain scoped responsibility. |
| `security-review` | YES | High-risk boundary review is structurally valuable; do not activate for harmless copy edits. | No replacement proposed; retain scoped responsibility. |
| `skill-creator` | YES | Important for creating/updating Skills; distinct from plugin packaging and installation. | No replacement proposed; retain scoped responsibility. |
| `skill-installer` | YES | Scoped installation workflow; no reason for implicit activation during ordinary coding. | No replacement proposed; retain scoped responsibility. |
| `strategic-compact` | CONDITIONAL | Useful milestone discipline, but its Claude hooks and native context management create redundancy/portability debt. | Keep explicit; native context management is fallback/authority. |
| `tdd-workflow` | YES | Strong test-first discipline; current mandatory unit/integration/E2E language conflicts with proportional task routing. | Keep conditional; no merge; remove universal mandate in vNext experiment only. |
| `verification-loop` | YES | Essential evidence gate; must report claims/evidence/gaps and defer iterative assurance to gauntlet. | Keep separate; authoritative evidence layer. |
| `video-editing` | YES | Distinct real-footage pipeline; its toolchain dependencies should be checked before loading the full body. | No replacement proposed; retain scoped responsibility. |
| `vps-truth-source` | YES | High local value for infrastructure truth, but machine-specific paths and memory assumptions make implicit use unsafe. | No replacement proposed; retain scoped responsibility. |
| `x-api` | YES | Useful X API integration guidance; references absent connections-optimizer and must degrade gracefully. | No replacement proposed; retain scoped responsibility. |

## Individual evidence ledger

Each verdict is tied to the same five evidence classes. An empty behavioral case list means the Skill was not selected in the five-case probe; it is not evidence of no value.
- `api-design` — static: inventory `523 lines/1614 words`; behavioral: S3; overlap: `0.18` cluster `API/backend/security`; cost/benefit: `403.5` words/gain point, frequency MEDIUM inferred; activation: `GOOD-NARROW`; direct check: NOT_RUN; confidence: **MEDIUM**.
- `article-writing` — static: inventory `79 lines/448 words`; behavioral: none observed; overlap: `0.10` cluster `content/crosspost`; cost/benefit: `149.3` words/gain point, frequency LOW inferred; activation: `GOOD`; direct check: NOT_RUN; confidence: **MEDIUM**.
- `backend-patterns` — static: inventory `598 lines/1654 words`; behavioral: S3; overlap: `0.24` cluster `API/backend/security`; cost/benefit: `330.8` words/gain point, frequency MEDIUM inferred; activation: `GOOD-NARROW`; direct check: NOT_RUN; confidence: **MEDIUM**.
- `bun-runtime` — static: inventory `84 lines/386 words`; behavioral: none observed; overlap: `0.09` cluster `frontend/runtime/docs`; cost/benefit: `193.0` words/gain point, frequency LOW inferred; activation: `NARROW`; direct check: NOT_RUN; confidence: **LOW**.
- `claude-api` — static: inventory `337 lines/930 words`; behavioral: none observed; overlap: `0.04` cluster `provider integrations`; cost/benefit: `310.0` words/gain point, frequency LOW inferred; activation: `NARROW`; direct check: NOT_RUN; confidence: **LOW**.
- `coding-standards` — static: inventory `549 lines/1698 words`; behavioral: none observed; overlap: `0.22` cluster `quality conventions`; cost/benefit: `566.0` words/gain point, frequency MEDIUM inferred; activation: `TOO-BROAD`; direct check: NOT_RUN; confidence: **MEDIUM**.
- `content-engine` — static: inventory `131 lines/695 words`; behavioral: none observed; overlap: `0.33` cluster `content/crosspost`; cost/benefit: `173.8` words/gain point, frequency LOW inferred; activation: `BROAD`; direct check: NOT_RUN; confidence: **MEDIUM**.
- `crosspost` — static: inventory `111 lines/570 words`; behavioral: none observed; overlap: `0.30` cluster `content/crosspost`; cost/benefit: `190.0` words/gain point, frequency LOW inferred; activation: `GOOD`; direct check: NOT_RUN; confidence: **MEDIUM**.
- `deep-research` — static: inventory `155 lines/669 words`; behavioral: none observed; overlap: `0.17` cluster `research`; cost/benefit: `167.2` words/gain point, frequency LOW inferred; activation: `BROAD`; direct check: NOT_RUN; confidence: **MEDIUM**.
- `dmux-workflows` — static: inventory `144 lines/726 words`; behavioral: none observed; overlap: `0.08` cluster `control plane`; cost/benefit: `363.0` words/gain point, frequency LOW inferred; activation: `NARROW`; direct check: NOT_RUN; confidence: **MEDIUM**.
- `documentation-lookup` — static: inventory `90 lines/718 words`; behavioral: S3; overlap: `0.16` cluster `research`; cost/benefit: `179.5` words/gain point, frequency MEDIUM inferred; activation: `GOOD`; direct check: NOT_RUN; confidence: **MEDIUM**.
- `e2e-testing` — static: inventory `326 lines/817 words`; behavioral: S2; overlap: `0.20` cluster `quality`; cost/benefit: `204.2` words/gain point, frequency MEDIUM inferred; activation: `GOOD`; direct check: NOT_RUN; confidence: **MEDIUM**.
- `elevenlabs-api` — static: inventory `96 lines/340 words`; behavioral: none observed; overlap: `0.10` cluster `media`; cost/benefit: `113.3` words/gain point, frequency LOW inferred; activation: `NARROW`; direct check: NOT_RUN; confidence: **LOW**.
- `engineering-framework` — static: inventory `109 lines/1519 words`; behavioral: S2; overlap: `0.30` cluster `control plane`; cost/benefit: `303.8` words/gain point, frequency MEDIUM inferred; activation: `GOOD-WITH-SCALE`; direct check: engineering-framework doctor/evals/tests; confidence: **HIGH**.
- `eval-harness` — static: inventory `236 lines/795 words`; behavioral: none observed; overlap: `0.16` cluster `assurance`; cost/benefit: `198.8` words/gain point, frequency UNKNOWN inferred; activation: `NARROW`; direct check: NOT_RUN; confidence: **MEDIUM**.
- `everything-claude-code-conventions` — static: inventory `442 lines/1452 words`; behavioral: none observed; overlap: `0.15` cluster `quality conventions`; cost/benefit: `726.0` words/gain point, frequency LOW inferred; activation: `TOO-BROAD`; direct check: NOT_RUN; confidence: **MEDIUM**.
- `exa-search` — static: inventory `170 lines/667 words`; behavioral: S4; overlap: `0.22` cluster `research`; cost/benefit: `166.8` words/gain point, frequency MEDIUM inferred; activation: `GOOD-BUT-TOOL-DRIFT`; direct check: NOT_RUN; confidence: **MEDIUM**.
- `fal-ai-media` — static: inventory `277 lines/914 words`; behavioral: none observed; overlap: `0.21` cluster `media`; cost/benefit: `304.7` words/gain point, frequency LOW inferred; activation: `NARROW`; direct check: NOT_RUN; confidence: **LOW**.
- `frontend-patterns` — static: inventory `642 lines/1602 words`; behavioral: none observed; overlap: `0.21` cluster `frontend/runtime/docs`; cost/benefit: `320.4` words/gain point, frequency MEDIUM inferred; activation: `BROAD`; direct check: NOT_RUN; confidence: **MEDIUM**.
- `frontend-slides` — static: inventory `184 lines/986 words`; behavioral: none observed; overlap: `0.09` cluster `media`; cost/benefit: `328.7` words/gain point, frequency LOW inferred; activation: `GOOD`; direct check: NOT_RUN; confidence: **LOW**.
- `gauntlet-loop` — static: inventory `103 lines/1289 words`; behavioral: S5; overlap: `0.31` cluster `assurance`; cost/benefit: `257.8` words/gain point, frequency LOW inferred; activation: `LARGE-REVIEW-GATED`; direct check: NOT_RUN; confidence: **MEDIUM**.
- `graphic-creation` — static: inventory `97 lines/479 words`; behavioral: none observed; overlap: `0.18` cluster `media`; cost/benefit: `119.8` words/gain point, frequency LOW inferred; activation: `TOO-BROAD`; direct check: NOT_RUN; confidence: **MEDIUM**.
- `imagegen` — static: inventory `315 lines/2761 words`; behavioral: none observed; overlap: `0.20` cluster `media`; cost/benefit: `690.2` words/gain point, frequency LOW inferred; activation: `GOOD`; direct check: NOT_RUN; confidence: **MEDIUM**.
- `investor-materials` — static: inventory `96 lines/429 words`; behavioral: none observed; overlap: `0.12` cluster `investor/content`; cost/benefit: `143.0` words/gain point, frequency LOW inferred; activation: `GOOD`; direct check: NOT_RUN; confidence: **LOW**.
- `investor-outreach` — static: inventory `91 lines/441 words`; behavioral: none observed; overlap: `0.12` cluster `investor/content`; cost/benefit: `147.0` words/gain point, frequency LOW inferred; activation: `GOOD`; direct check: NOT_RUN; confidence: **LOW**.
- `market-research` — static: inventory `75 lines/330 words`; behavioral: none observed; overlap: `0.16` cluster `research`; cost/benefit: `110.0` words/gain point, frequency LOW inferred; activation: `GOOD`; direct check: NOT_RUN; confidence: **MEDIUM**.
- `nextjs-turbopack` — static: inventory `44 lines/330 words`; behavioral: none observed; overlap: `0.18` cluster `frontend/runtime/docs`; cost/benefit: `110.0` words/gain point, frequency LOW inferred; activation: `VERSION-GATED`; direct check: NOT_RUN; confidence: **MEDIUM**.
- `openai-docs` — static: inventory `38 lines/701 words`; behavioral: none observed; overlap: `0.11` cluster `system/control`; cost/benefit: `175.2` words/gain point, frequency MEDIUM inferred; activation: `GOOD`; direct check: NOT_RUN; confidence: **MEDIUM**.
- `orchestrate` — static: inventory `54 lines/685 words`; behavioral: S5; overlap: `0.27` cluster `control plane`; cost/benefit: `171.2` words/gain point, frequency LOW inferred; activation: `COMPLEXITY-GATED`; direct check: NOT_RUN; confidence: **MEDIUM**.
- `plugin-creator` — static: inventory `249 lines/1451 words`; behavioral: none observed; overlap: `0.14` cluster `system/control`; cost/benefit: `483.7` words/gain point, frequency LOW inferred; activation: `EXPLICIT`; direct check: NOT_RUN; confidence: **MEDIUM**.
- `review-agent` — static: inventory `57 lines/418 words`; behavioral: none observed; overlap: `0.11` cluster `assurance`; cost/benefit: `104.5` words/gain point, frequency LOW inferred; activation: `EXPLICIT-ONLY`; direct check: NOT_RUN; confidence: **LOW**.
- `security-review` — static: inventory `495 lines/1681 words`; behavioral: S2, S3, S5; overlap: `0.23` cluster `quality`; cost/benefit: `336.2` words/gain point, frequency MEDIUM inferred; activation: `BOUNDARY-GATED`; direct check: NOT_RUN; confidence: **MEDIUM**.
- `skill-creator` — static: inventory `229 lines/2069 words`; behavioral: none observed; overlap: `0.14` cluster `system/control`; cost/benefit: `517.2` words/gain point, frequency LOW inferred; activation: `EXPLICIT`; direct check: NOT_RUN; confidence: **MEDIUM**.
- `skill-installer` — static: inventory `58 lines/443 words`; behavioral: none observed; overlap: `0.08` cluster `system/control`; cost/benefit: `147.7` words/gain point, frequency LOW inferred; activation: `EXPLICIT`; direct check: NOT_RUN; confidence: **MEDIUM**.
- `strategic-compact` — static: inventory `103 lines/573 words`; behavioral: none observed; overlap: `0.11` cluster `control plane`; cost/benefit: `286.5` words/gain point, frequency LOW inferred; activation: `TOO-BROAD`; direct check: NOT_RUN; confidence: **MEDIUM**.
- `tdd-workflow` — static: inventory `410 lines/1261 words`; behavioral: S2, S3; overlap: `0.22` cluster `quality`; cost/benefit: `315.2` words/gain point, frequency MEDIUM inferred; activation: `OVER-STRICT`; direct check: NOT_RUN; confidence: **MEDIUM**.
- `verification-loop` — static: inventory `126 lines/393 words`; behavioral: none observed; overlap: `0.17` cluster `quality`; cost/benefit: `78.6` words/gain point, frequency HIGH inferred; activation: `GOOD-WITH-STOP-CONTRACT`; direct check: NOT_RUN; confidence: **MEDIUM**.
- `video-editing` — static: inventory `308 lines/1334 words`; behavioral: none observed; overlap: `0.20` cluster `media`; cost/benefit: `444.7` words/gain point, frequency LOW inferred; activation: `GOOD`; direct check: NOT_RUN; confidence: **LOW**.
- `vps-truth-source` — static: inventory `71 lines/366 words`; behavioral: none observed; overlap: `0.00` cluster `operations`; cost/benefit: `91.5` words/gain point, frequency LOW inferred; activation: `EXPLICIT-ONLY`; direct check: NOT_RUN; confidence: **MEDIUM**.
- `x-api` — static: inventory `230 lines/727 words`; behavioral: none observed; overlap: `0.14` cluster `content/integrations`; cost/benefit: `242.3` words/gain point, frequency LOW inferred; activation: `GOOD-BUT-MISSING-DEPENDENCY`; direct check: NOT_RUN; confidence: **LOW**.

## Confidence

High confidence is reserved for filesystem/hash/provenance and engineering package checks. Most value/routing rows are medium or low because the host lacks causal load telemetry and the benchmark sample is intentionally small.
