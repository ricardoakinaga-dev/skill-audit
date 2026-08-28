---
name: engineering-framework-vnext
description: Use for substantial, cross-domain, risky, or multi-file work when requirements, constraints, architecture, an execution graph, and a quality target must be made explicit. Skip for a trivial isolated edit unless the user asks for a formal plan.
---

# Engineering Framework vNext (experiment only)

Input: user outcome, repository rules, risk signals, and available capabilities.

Output: requirements; non-goals; scale/risk; architecture decision; execution graph; acceptance criteria; quality target; unresolved assumptions.

Boundary: this Skill is a director. It does not implement worker tasks, force TDD/E2E, delegate by default, or issue the final assurance verdict.

Stop: hand off the graph to `orchestrate` only when independent lanes and bounded retry budgets are justified.
