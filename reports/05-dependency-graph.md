# 05 — Dependency Graph

The graph separates explicit references, runtime dependencies, and capability overlap. An edge is not an instruction to install or change anything.

## Explicit/runtime dependencies

| Consumer | Dependency | Status | Evidence |
| --- | --- | --- | --- |
| `crosspost` | `content-engine` | VERIFIED | Description and body state that crosspost uses content-engine patterns |
| `deep-research` | Exa/Firecrawl/search provider | VERIFIED in text; runtime availability conditional | Skill body |
| `documentation-lookup` | Context7 MCP | VERIFIED in text/config surface; auth/use separate | Skill body + MCP inventory |
| `exa-search` | Exa MCP | VERIFIED in text/config surface; tool surface drift observed | Skill body + live tool list |
| `e2e-testing` | Playwright | VERIFIED in text/config surface | Skill body + MCP inventory |
| `graphic-creation` / `imagegen` | native image generation | VERIFIED overlap | live native tool + Skill instructions |
| `video-editing` | FFmpeg/Remotion/fal/ElevenLabs/Descript/CapCut | VERIFIED in text; availability conditional | Skill body |
| `fal-ai-media` | fal.ai MCP/API | VERIFIED in text; authentication not proven | Skill body |
| `elevenlabs-api` | ElevenLabs API key/backend boundary | VERIFIED in text; secret not inspected | Skill body |
| article/content/crosspost/investor/X | `brand-voice` | **UNKNOWN / absent from scanned roots** | references in article:28, content:39/41/43/52/129, crosspost:40/109, investor:29, x-api:216/227 |
| fal/video | `videodb` | **UNKNOWN / absent from scanned roots** | references in fal:231/275, video:42/307 |
| `strategic-compact` | `continuous-learning` | **UNKNOWN / absent from scanned roots** | reference at line 103 |
| `frontend-slides` | `liquid-glass-design` | **UNKNOWN / absent from scanned roots** | reference at line 174 |
| `x-api` | `connections-optimizer` | **UNKNOWN / absent from scanned roots** | reference at line 230 |
| `dmux-workflows` | tmux + external harnesses | VERIFIED in text; not a Codex-native prerequisite | Skill body |

## Structural hazards

- `engineering-framework` and `orchestrate` both use “complex/large” triggers but must not both become mandatory. The director emits an execution graph; orchestrate consumes it only when parallelism/delegation is justified.
- `verification-loop` and `gauntlet-loop` both verify, but one should produce claims/evidence/gaps and the other should judge the quality bar independently.
- `tdd-workflow` and `engineering-framework` can disagree on proportionality; TDD should be a quality tactic selected by change risk, not a universal routing gate.
- Native web, Context7, Playwright, image generation, and multi-agent tools overlap direct capability. Skills can add policy/context, but should not claim provider activation when a native surface is sufficient.

The machine graph is in `data/capability-graph.json` and `diagrams/dependency-graph.mmd`.
