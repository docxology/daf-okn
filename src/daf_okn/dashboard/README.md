# Static graph dashboard

[`build_payload`](dashboard_payload.py) prepares summary statistics and node and
edge tables from a `GraphDocument`. [`build_dashboard`](dashboard.py) writes a
self-contained HTML page with an embedded PNG. Open the file locally to inspect
the graph. The OKN navigation links open the upstream sites when followed.

From the repository root, use a graph produced by the
[offline quickstart](../../../README.md#quickstart).

```bash
uv run --locked python scripts/build_dashboard.py \
    --graph output/quickstart/graph.json --out output/quickstart/dashboard.html
```

`--metrics` accepts a JSON object of precomputed statistics. The dashboard
computes its own summary when you omit that option.
