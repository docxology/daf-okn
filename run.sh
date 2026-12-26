#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
bash scripts/gate.sh
# equivalent direct test command:
uv run --locked --extra dev python -m pytest tests/ --cov=src --cov-branch --cov-fail-under=90
