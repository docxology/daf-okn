# Open Knowledge Network workflows

Start with the [offline fixture walkthrough](../../README.md#quickstart) to
export a sample vault, verify its graph report, and open the local dashboard.

| Task | Guide |
| --- | --- |
| Browse the catalog or inspect endpoint conventions | [OKN overview](okn-overview.md) and [API notes](api-notes.md) |
| Understand graph identity, statements, and metrics | [Graph methods](graph-methods.md) and [document and concept model](entity-model.md) |
| Prepare a local package for registry review | [Contribution workflow](../../README.md#contributing-a-graph-to-the-okn-registry) |
| Capture or replay a cross-graph join | [Cross-graph workflow](cross-graph.md), [custody and replay](custody-and-replay.md), and [offline explanations](join-explanations.md) |
| Trace the September 2026 registry references | [Capture index](INDEX.md), [registry book](registry-book.md), [registry help](registry-help.md), and [contribution digest](contribute.md) |

From the repository root, use a saved `kgs.yaml` catalog to list graphs locally.

```bash
uv run --locked daf-okn pull list --kgs-path /path/to/kgs.yaml
```

`pull list` and `pull snapshot` accept a saved catalog. `pull query` contacts the
graph endpoint. Use the [live registry](https://registry.okn.us/) for current
service and contribution details.
