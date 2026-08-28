# 16 — Capability Stack V2

```text
CODEX CAPABILITY STACK V2
│
├── CONTROL PLANE
│   ├── engineering-framework (director; scale + requirements + graph)
│   ├── orchestrate (conditional executor)
│   └── context manager (explicit milestones; native context authority)
│
├── ENGINEERING SPECIALISTS
│   ├── api-design
│   ├── backend-patterns
│   ├── frontend-patterns
│   ├── nextjs-turbopack / bun-runtime (version-gated)
│   └── documentation-lookup (current docs when uncertainty exists)
│
├── QUALITY
│   ├── security-review (trust-boundary gated)
│   ├── tdd-workflow (conditional test-first tactic)
│   ├── e2e-testing (critical-flow gated)
│   └── verification-loop (claims + evidence + regression)
│
├── ASSURANCE
│   ├── gauntlet-loop (independent critique + stop)
│   ├── eval-harness (persistent regression suite, Codex-adapted)
│   └── review-agent (internal explicit-only critic)
│
├── RESEARCH
│   ├── openai-docs (OpenAI authority)
│   ├── exa-search / native web (provider choice)
│   ├── deep-research (synthesis)
│   └── market-research (decision framing)
│
├── CREATIVE / MEDIA
│   ├── content-engine → crosspost
│   ├── article-writing / investor-materials / investor-outreach
│   ├── imagegen / graphic-creation
│   ├── video-editing / frontend-slides
│   └── fal-ai-media / elevenlabs-api (provider gated)
│
└── INTEGRATIONS / OPERATIONS
    ├── x-api / claude-api
    ├── plugin-creator / skill-creator / skill-installer
    ├── vps-truth-source (explicit-only local operations)
    └── dmux-workflows (explicit cross-harness)
```

## Design principles

- One director, one executor, one evidence owner, one independent assurance owner.
- Specialists are composable overlays, not a mandatory universal workflow.
- Native tools remain the execution authority; Skills add judgment, contracts, and provider policy.
- Every high-cost loop has a stop state and a handoff artifact.
- `.agents/skills/engineering-framework` is the policy canonical; the identical `.codex` copy is retained pending controlled precedence validation.

Diagram: `diagrams/capability-stack-v2.mmd`.
