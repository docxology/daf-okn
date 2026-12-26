# Verification — daf-okn

Run these checks from a clean checkout:

```bash
bash scripts/gate.sh
# equivalent direct test command:
uv run --locked --extra dev python -m pytest tests/ --cov=src --cov-branch --cov-fail-under=90
```

| Surface | Verified by |
| --- | --- |
| Tests | CI (`.github/workflows/ci.yml`) runs lint/type checks and the pytest gate with coverage across Python 3.14 and 3.15. |
| Repository standard | `scripts/check_compliance.py --root .` from the docxology public repository standard tooling |
| Manuscript sources | every section listed in `docs/manuscript/config.yaml` exists, is non-empty, and contains no unresolved placeholders |
| Versioning | version `2026.12.12` is aligned across `pyproject.toml`, `CITATION.cff`, `CHANGELOG.md`, and package metadata where present |

## Expected results

All commands above pass from a clean checkout. Record exact command output when
changing results, figures, or manuscript claims.
