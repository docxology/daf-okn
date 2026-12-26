# Getting started

DAF-OKN: pull, analyze, visualize, and contribute to Open Knowledge Network (okn.us) knowledge graphs.

## Install and run local checks

```bash
uv sync --locked --extra dev
uv run --locked daf-okn --version
```

## Verification

```bash
bash scripts/gate.sh
# equivalent direct test command:
uv run --locked --extra dev python -m pytest tests/ --cov=src --cov-branch --cov-fail-under=90
```

Inspect [../verification.md](../verification.md) for what each check proves and
[../repository-standard.md](../repository-standard.md) for the repository
contract. See [../README.md](../README.md) for the documentation front door.
