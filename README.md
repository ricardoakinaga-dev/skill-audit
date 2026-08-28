# Forensic Codex Skill Audit

Audit workspace for the installed Codex capability stack, observed on
2026-08-28. Original Skills and source repositories were not modified.

Start with:

1. [`reports/00-executive-summary.md`](reports/00-executive-summary.md)
2. [`reports/99-final-audit.md`](reports/99-final-audit.md)
3. [`reports/17-skill-verdicts.md`](reports/17-skill-verdicts.md)
4. [`reports/02b-skill-provenance.md`](reports/02b-skill-provenance.md)

Machine data is under [`data/`](data/), diagrams under [`diagrams/`](diagrams/),
vNext proposals under [`experiments/`](experiments/), and permanent eval
fixtures under [`evals/`](evals/).

## Reproducible checks

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/collect_inventory.py
PYTHONDONTWRITEBYTECODE=1 python3 scripts/verify_audit.py
```

`verify_audit.py` checks all 41 original Skill hashes, generated artifact
shape, provenance raw-content hashes/diffs, executable framework evidence, and
the mandatory tables. HTTP 403/404 provenance warnings are preserved as
limitations, not converted into success.
