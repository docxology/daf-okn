# tests/figures/ — figures-cluster behavior tests

Mirrors `src/daf_okn/figures/` (SUBMODULAR-CODE-2):
deterministic matplotlib figure builders — the network figure
(`plot_network`, `network_figure_bytes`) and the registry-catalog bar chart
(`plot_graph_catalog`). See [`../AGENTS.md`](../AGENTS.md) for the testing
contract.

## Hosted CI fixture probe

This file is intentionally touched by the public fixture-only pull request for
[`docxology/daf-stack#57`](https://github.com/docxology/daf-stack/issues/57).
The change exercises the hosted CI workflow on an exact public head and does
not alter the figure builders or their tests.
