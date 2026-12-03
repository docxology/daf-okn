# Dashboard module guide

Read the [package contract](../AGENTS.md) and [dashboard overview](README.md).

- Keep summary and table data in [`dashboard_payload.py`](dashboard_payload.py).
  Keep HTML assembly in [`dashboard.py`](dashboard.py) and reuse the network
  figure producer in [`figures/`](../figures/README.md).
- Preserve escaped graph text and the embedded figure. Verify both documented
  entry points, `daf-okn visualize` and `scripts/build_dashboard.py`, with a
  local graph and the [dashboard tests](../../../tests/dashboard/README.md).
