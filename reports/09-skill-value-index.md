# 09 — Skill Value Index

The score is a coarse prioritization index. It combines capability gain, systemic impact, evidence strength, overlap/portability risk, and context cost. Integer scores are deliberately coarse; they should not be read as percentage quality.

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

## Interpretation

The score is useful for sequencing only. Direct executable evidence exists for the engineering-framework package; most other rows combine static evidence, lexical overlap, native redundancy, activation observations, and explicit confidence. A high score does not authorize an unconditional implicit activation; a low score does not authorize removal.
