# Testing

CI (`.github/workflows/ci.yml`) runs lint/type checks and the pytest gate with coverage across Python 3.14 and 3.15.

Run the local test checks with:

```bash
bash scripts/gate.sh
# equivalent direct test command:
uv run --locked --extra dev python -m pytest tests/ --cov=src --cov-branch --cov-fail-under=90
```

Keep tests deterministic, offline, and based on real files or crafted temporary fixtures.
