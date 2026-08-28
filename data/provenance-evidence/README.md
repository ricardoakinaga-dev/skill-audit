# Frozen Provenance Evidence

This directory is a read-only evidence bundle captured by
`scripts/collect_provenance_evidence.py`. It contains:

- `manifest.json`: local/source hashes, raw-content URLs, HTTP statuses, line
  counts, and reproducible diff statistics;
- `raw/`: raw current fork/upstream/custom Skill responses or preserved 404/error
  bodies;
- `api/`: raw GitHub API responses or the preserved rate-limit response;
- `normalized-query-ledger.json`: normalized facts from successful earlier
  read-only queries, explicitly not presented as raw payloads.

Re-run the collector to refresh the snapshot only when a new audit observation
is intended. It never writes to GitHub or changes installed/source Skills.
