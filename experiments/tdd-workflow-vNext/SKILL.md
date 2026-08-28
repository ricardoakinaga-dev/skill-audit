---
name: tdd-workflow-vnext
description: Use when a change needs test-first development because it adds behavior, fixes a reproducible bug, changes a public contract, or carries meaningful regression risk. Do not require a full unit/integration/E2E matrix for a trivial edit; select the smallest credible test level.
---

# TDD Workflow vNext (experiment only)

Input: acceptance criteria, public boundary, risk, repository test runner, and optional plan.

Output: test target; RED evidence; minimal implementation; GREEN evidence; focused regression; coverage result when the project defines a meaningful threshold.

Boundary: tests are evidence, not a universal process tax. E2E/security/integration overlays are selected by boundary and risk.
