# 03 — Static Audit

**Evidence class:** static analysis of the frozen filesystem snapshot. Static analysis is evidence of structure and risk, not proof of runtime selection or quality.

## Metadata and packaging

| Check | Result |
| --- | --- |
| Canonical names scanned | 40 |
| Parseable `name` + `description` | 40 / 40 |
| `agents/openai.yaml` present | 40 / 40 |
| Explicit implicit invocation true | 32 |
| Explicit implicit invocation false | 1 (`review-agent`) |
| Implicit invocation unspecified | 7 (system/custom defaults must be treated as runtime-sensitive) |
| Exact same-content groups | 1 (`engineering-framework`) |

The two `engineering-framework/SKILL.md` files are byte-identical. The `.codex` package has generated Python cache extras, but no content difference. This is a duplication/precedence risk; it is not a reason to delete either original in this audit.

## Instruction risks tied to evidence

- `tdd-workflow` states an 80%+ unit/integration/E2E requirement for every feature, bug fix, and refactor. This is structurally stricter than the proportional T0/T1/T2 routing described by `engineering-framework`.
- `graphic-creation` uses an intentionally broad “any graphic” trigger. It can be useful, but it increases false-positive competition with system image generation and media-provider Skills.
- `strategic-compact` references Claude hooks/settings and a Claude memory lifecycle; `eval-harness` references `.claude/evals`; `exa-search` and `fal-ai-media` include provider/config assumptions. These are portability debt, not proof of uselessness.
- Multiple Skills reference absent optional capabilities: `brand-voice` (article/content/crosspost/investor/X), `videodb` (fal/video), `continuous-learning` (strategic-compact), `liquid-glass-design` (frontend-slides), and `connections-optimizer` (x-api). The references are documented as unresolved rather than silently treated as installed dependencies.

## engineering-framework duplicate forensic result

- `.agents` path: `/home/ricardo/.agents/skills/engineering-framework/SKILL.md`
- `.codex` path: `/home/ricardo/.codex/skills/engineering-framework/SKILL.md`
- SHA-256: `07bd0b05f21561bd8380eecc54a89a96cfcd472b77b6f76b44dfbb149eaff784`
- Content comparison: **IDENTICAL**.
- Discovery: both roots are present in the current installation; official current docs describe `.agents` as the documented user scope, while `.codex` is an observed compatibility surface here. Exact precedence is **UNKNOWN** without an exposed host-load trace.
- Risk: shadowing or version divergence if one copy is changed later; current version divergence is absent.
- Recommendation: designate `.agents` as canonical by policy, keep the `.codex` copy untouched until a controlled migration/disable decision is authorized, and add a duplicate-hash validator.

## Negative evidence

No source Skill was overwritten, deleted, installed, or updated. No global configuration was changed. Absence of a finding means only that this static scan did not detect it.
