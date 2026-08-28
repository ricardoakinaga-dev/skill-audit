---
name: verification-loop-vnext
description: Use after an implementation or artifact exists when acceptance claims need exact checks, evidence, regression status, and a bounded decision. Do not start an open-ended repair loop for a one-line isolated edit without a relevant check.
---

# Verification Loop vNext (experiment only)

Input: artifact, acceptance criteria, baseline, required checks, and resource budget.

Output: verified claims; failed claims; exact commands/results; regressions; missing evidence; PASS, CONDITIONAL PASS, or FAIL with confidence.

Stop: after two unchanged hypotheses, repeated failure, or exhausted budget, escalate with the evidence instead of retrying identically.
