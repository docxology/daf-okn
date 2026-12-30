# Evidence and Verification {#sec:evidence}

## Measured quantities

The analysis report for the exported cognitive knowledge graph is the sole source of the numbers below. [@tbl:graph_metrics] lists each quantity with the token that carries it and the report field it comes from. Every value is hydrated by `generate_variables`; none is typed into this file.

| Quantity | Token | Report source |
|---------------------------|-----------------------------------|--------------------------------------|
| Graph name | `{{GRAPH_NAME}}` | `graph_name` |
| Projected nodes | {{NODE_COUNT}} | `metrics.node_count` |
| Projected directed edges | {{EDGE_COUNT}} | `metrics.edge_count` |
| Density | {{DENSITY_PCT}}% | `metrics.density` |
| Weakly connected components | {{WEAKLY_CONNECTED_COMPONENTS}} | `metrics.weakly_connected_components` |
| Strongly connected components | {{STRONGLY_CONNECTED_COMPONENTS}} | `metrics.strongly_connected_components` |
| Mean degree | {{MEAN_DEGREE}} | `metrics.mean_degree` |
| Triangles (undirected projection) | {{TRIANGLE_COUNT}} | `metrics.triangles` |
| Most central node | `{{TOP_NODE_LABEL}}` | `metrics.top_central_nodes[0][0]` |
| Its centrality score (betweenness by default; degree with `--no-centrality`) | {{TOP_NODE_CENTRALITY}} | `metrics.top_central_nodes[0][1]` |
: Structural quantities reported for the analyzed graph, the token that carries each, and the report field it is read from. {#tbl:graph_metrics}

Three readings follow from the definitions rather than from the values. The node and edge counts are *projected* counts under [@def:projection]; the record and statement counts in the same report are larger when parallel predicates or duplicate records exist, and the gap is exact under [@eq:record_partition]. The weak and strong component counts describe connectivity of the same projection used for density, not of the underlying vault or RDF dataset. The top central node is the maximum of the betweenness ranking by default (or the degree ranking when `--no-centrality` is used) under the deterministic order of [@prop:deterministic_ranking]; a different centrality choice can select a different node, which is why the default report stores both centrality mappings and the ranking.

The report also carries a `problems` list. A run whose list is non-empty has measurements but no validity claim: the counts describe an invalid document, and the `analyze` command exits nonzero.

## Environment and configuration provenance

[@tbl:environment] records the runtime that produced the hydrated values. These are generation-time tokens, not constants of the report: two runs on different interpreters or library versions produce different rows for the same graph.

| Property | Value |
|---|---|
| Python | {{PYTHON_VERSION}} |
| NetworkX | {{NETWORKX_VERSION}} |
| Matplotlib | {{MATPLOTLIB_VERSION}} |
| Platform | {{PLATFORM}} |
| Generated | {{GENERATION_TIMESTAMP}} |
: Runtime provenance recorded when the manuscript variables are generated. {#tbl:environment}

The configuration is bound by content, not by filename: `{{CONFIG_HASH}}` is the truncated SHA-256 of `docs/manuscript/config.yaml`, so any byte change to the configuration produces a different hash and a different rendered edition. The same configuration identifies the paper as "{{CONFIG_TITLE}}" version {{CONFIG_VERSION}}, with first author {{CONFIG_FIRST_AUTHOR}}. Setting `SOURCE_DATE_EPOCH` pins the generation timestamp, which is the only field in the token map that otherwise varies between identical runs.

## The artifact chain

[@fig:artifact_chain] is the custody chain for the published numbers. Each arrow is a file read by the next producer, and each file has exactly one producer.

::: {#fig:artifact_chain}

```mermaid
flowchart LR
  REG["registry_snapshot.yaml"] --> KG["cognitive_kg.json"]
  KG --> REP["graph_report.json"]
  REP --> VAR["manuscript_variables.json"]
  VAR --> RES["resolved chapters"]
  RES --> REN["PDF and HTML editions"]
  KG --> PKG["contribution package"]
  PKG --> REC["provenance_record.json"]
```
<!-- alt: The registry snapshot and the exported graph feed the analysis report, which feeds the manuscript variable map and the resolved chapters that render to PDF and HTML; the graph also feeds a package whose hashes are recorded separately. -->

*Custody chain from registry capture to rendered edition, with packaging and its hashed receipt on a separate branch.*

:::

[@fig:artifact_chain] has two properties that are easy to miss. The rendered editions consume resolved chapters, not the authored ones, so a token left unresolved stays visible in the edition as `N/A` or as literal braces rather than being silently omitted. And the provenance receipt is a sibling of the graph-analysis path, not a parent: packaging does not depend on the manuscript run, and the manuscript does not depend on a submitted package.

## Verification

The repository gate is `scripts/gate.sh`: `ruff check`, `mypy -p daf_okn`, then `pytest tests/ --cov=src --cov-branch --cov-fail-under=90`. The coverage gate covers branches, not only statements, and is declared in `pyproject.toml`; a green run with zero collected tests is not treated as a pass.

Tests follow a zero-mock policy: no `unittest.mock`, `MagicMock` or `@patch` in `tests/`. Network behavior is exercised through an injected session stub, cross-graph paths run against real files and a local HTTP server, and the custody checks carry rejecting controls beside accepting ones — a manifest with a traversal name, a symlinked source, a duplicate statement or a divergent RDF export must fail, and the tests assert the failure rather than only the happy path.

Three checks are specific to this report. The token regression test scans every chapter for placeholders and fails when a token has no producer ([@sec:architecture]). `daf-okn status` re-derives graph validity and, when given a report, recomputes its fields and compares them to the stored bytes it hashed. `daf-okn explain-join --check` recomputes a support directory and compares every output byte and the exact inventory.

What these checks establish is bounded. Hash comparison establishes consistency with the supplied manifest; it does not authenticate an unsigned manifest, a remote endpoint's assertion or a source revision, and it cannot detect a coordinated rewrite of every artifact and hash. The custody notes in `docs/okn/custody-and-replay.md` state the same limit. Structural validity establishes that records are internally consistent, not that the graph is complete or correct. A passing `status` observation states explicitly what it did not run: the native gate, the sidecar check and registry acceptance all remain `not_checked`.
