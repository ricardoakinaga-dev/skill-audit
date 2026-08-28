# 01 — Skill Inventory

**Status:** VERIFIED filesystem snapshot, observed 2026-08-28, runtime `codex-cli 0.150.1`.

## Scope

The discovery unit was a direct child directory containing `SKILL.md` in the system bundle, the Codex user root, and the `.agents` user root. The workspace was empty and is not a Git repository; it is being used only for audit artifacts.

| Surface | Path entries | Notes |
| --- | ---: | --- |
| System bundle | 6 | bundled capabilities; includes hidden `review-agent` |
| Codex user root | 6 | six user-installed/custom capabilities |
| `.agents` user root | 29 | ECC snapshot plus custom `engineering-framework` |
| **Total** | **41** | exact path count |

The snapshot contains **40 unique declared names** and **39 visible names** excluding the system-internal `review-agent`. `engineering-framework` occurs twice, once in each user root, with identical SHA-256 `07bd0b05f21561bd8380eecc54a89a96cfcd472b77b6f76b44dfbb149eaff784`; the complete duplicate-path list is in `data/skills-inventory.json`.

The visible canonical bodies contain approximately **8,475 lines / 36,943 words**. The catalog name/description/path projection is approximately **13,040 characters**, above the documented 8,000-character progressive-disclosure proxy when all visible entries are projected together. This is a context-pollution risk, not proof that every body is loaded on every turn.

## Integrity findings

- All 40 canonical records have parseable frontmatter with `name` and `description`.
- All canonical records have an `agents/openai.yaml` in the scanned install, including the system records. `review-agent` is the exception to implicit invocation: it explicitly sets `allow_implicit_invocation: false`.
- Installed Skill directories do not expose independent Git history. Provenance is therefore cross-checked against source repositories separately.
- Raw configuration values and credentials were intentionally omitted from the snapshot.

## Evidence files

- Full machine-readable snapshot: `data/skills-inventory.json`.
- Duplicate engineering analysis: `reports/03-static-audit.md` and `reports/13-authority-model.md`.
- Official discovery/progressive-disclosure reference: [https://learn.chatgpt.com/docs/build-skills](https://learn.chatgpt.com/docs/build-skills).

## Limitations

Filesystem presence proves availability, not selection, loading, behavioral improvement, or authorship. The inventory is the baseline; no original Skill was edited.
