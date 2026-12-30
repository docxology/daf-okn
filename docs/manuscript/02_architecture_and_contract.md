# Architecture and Contract {#sec:architecture}

## Layers, purity, and orchestration

The package separates three layers. `src/daf_okn/core/` holds the graph model, validators, registry client, adapters, serializers and manuscript-variable logic, depending only on the standard library, `requests`, `networkx`, `rdflib` and `pyyaml`, with no I/O at import. `src/daf_okn/analysis/` composes core behavior into measurement and custody pipelines; `figures/` and `dashboard/` consume the same report payload. Scripts and the command line are thin orchestrators: parse arguments, call one entry point, print a result. Tests import `src/` directly and call scripts as subprocesses.

Dependency direction is enforced by review; it is why the offline surface is testable — an injected `requests.Session` replaces the network, and every artifact comes from a function returning a plain dictionary.

::: {#fig:pipeline_stages}

```mermaid
flowchart LR
  CAT["registry kgs.yaml"] --> PULL["pull_registry"]
  PULL --> SNAP["registry_snapshot.yaml"]
  VAULT["markdown vault"] --> EXP["export_cognitive_kb"]
  EXP --> KG["cognitive_kg.json"]
  KG --> ANA["run_analysis"]
  ANA --> REP["graph_report.json"]
  SNAP --> VIS["plot_graph_catalog"]
  KG --> VISN["plot_network"]
  REP --> HYD["generate_variables"]
  HYD --> CHAPTERS["resolved chapters"]
  KG --> PKG["validate_package"]
  PKG --> BUNDLE["package and receipt"]
```
<!-- alt: Two input paths, the registry catalog and a markdown vault, feed stages that write a snapshot, a graph document and an analysis report; the report feeds manuscript hydration, while the graph document feeds figure rendering and packaging. -->

*Stage graph of the implemented pipeline: registry and vault inputs converge on a graph document and one analysis report, which in turn feeds hydration, visualization and packaging.*

:::

[@fig:pipeline_stages] is the whole flow: the only fan-out that matters is `graph_report.json`, which figures, the dashboard and the manuscript all read instead of recomputing.

## Registry access

`OKNRegistry` (`src/daf_okn/core/registry.py`) is a dataclass with an optional injected session and a per-request timeout, `DEFAULT_TIMEOUT = 30.0` seconds. A default session is created lazily on first use. Every request routes through `_get` or `_post`, which raise `RegistryError(message, status=...)` on HTTP status 400 or above; payload parsing raises the same error with `status=None` when a body is not a JSON object or a SPARQL result envelope. `parse_kgs_yaml` validates the catalog envelope — a mapping with a `kgs` list whose entries are mappings — before any entry is used. `list_graphs(kgs_path=...)` reads a local copy for offline use, which is how the snapshot stage is replayed without network access.

[@tbl:client_surfaces] lists the documented surfaces and the client method for each. The SPARQL and TPF paths in the table share the base URL `https://apps.okn.us`. The client defines its endpoints as module constants in `src/daf_okn/core/registry.py`.

| Surface | Method | Documented fact encoded | Failure contract |
|------------------|----------------------------|------------------------------|------------------------|
| Registry metadata | `list_graphs`, `get_graph` | `kgs.yaml`, top-level `kgs` list | `RegistryError` on unparseable or wrongly shaped YAML |
| Per-graph SPARQL | `sparql(shortname=…)` | `/{shortname}/sparql`, JSON results | `RegistryError` on HTTP ≥ 400 or non-object JSON |
| Federation SPARQL | `sparql(federation=True)` | One triplestore, named graph per graph | Same; `ValueError` when `federation` and `void` are both set |
| VoID statistics | `sparql(void=True)` | `/okn-void/sparql` | Same |
| TPF fragments | `tpf(shortname, …)` | `/ldf/{shortname}`, Trig by default | `RegistryError` on HTTP ≥ 400 |
| Embeddings | `embedding_search(…)` | `POST /embeddings/query`, `text` or `node` feature | `ValueError` on an unknown feature type or both graph filters |
: Client surfaces, the method that consumes each, and the refusal each enforces. {#tbl:client_surfaces}

`sparql_rows` flattens each term to its `value` string after validating the envelope — correct for tabular display, wrong for graph import, which is why `bindings_to_graph` exists. Query targets are mutually exclusive except that a `shortname` takes precedence; an unselected target raises `ValueError` rather than guessing an endpoint.

## Term-preserving import

`bindings_to_graph` (`src/daf_okn/core/graph.py`) converts a SPARQL SELECT result — the `head.vars` / `results.bindings` shape served by the OKN endpoints [@sparql2013] — into a [@def:graph_document]. Variable roles come from conventional aliases (`s`, `subject`, `src`, `source`, `sub`, and analogues for predicate and object) with positional fallback; at least three distinct non-empty variables are required. Unbound rows are counted in `metadata.skipped_bindings`. A bound but malformed term raises `ValueError` instead of disappearing, so a partially wrong import cannot pass as a smaller graph.

Term encoding follows RDF 1.1 term equality [@rdf11concepts]. A URI keeps its full IRI as identifier and its local part as title; a blank node becomes `_:<label>`, scoped to the result document; a literal becomes a JSON-quoted lexical form extended with `^^<datatype>` unless the datatype is `xsd:string`, or with `@language` (lowercased, with simple and `xsd:string` forms normalized). Subjects must be IRIs or blank nodes and predicates IRIs; full predicate IRIs, including namespaces sharing a final path component, are preserved.

::: {#fig:identity_projection}

```mermaid
flowchart TD
  SPARQL["SPARQL JSON bindings"] --> TERM["bound RDF term"]
  TERM -->|uri| IRI["node id equals full IRI"]
  TERM -->|bnode| BN["node id equals _:label"]
  TERM -->|literal| LIT["node id equals quoted form plus datatype or language"]
  IRI --> REC["node and edge records"]
  BN --> REC
  LIT --> REC
  REC --> SIMPLE["simple projection for metrics"]
  REC --> MULTI["multigraph projection, record positions kept"]
```
<!-- alt: Bound RDF terms branch by term type into three identifier encodings, converge on node and edge records, and then split into a simple projection used for metrics and a multigraph projection that preserves record positions. -->

*Import and projection: term type determines the identifier encoding, and the record list is the parent of both projections; identity is fixed before any measurement.*

:::

[@fig:identity_projection] is the T2 control in structural form. Because the simple and multigraph projections share the same record list, a measurement can be recomputed under either contract from one document, and the difference between them is exactly the parallel-statement count in [@eq:record_partition].

## Measurement and report contract

In `src/daf_okn/analysis/pipeline.py`, the function `run_analysis(graph, out_dir)` computes `graph_stats` and `validate_graph` from `core/invariants.py`, then `compute_metrics` from `analysis/graph_metrics.py`, and writes one JSON object with sorted keys: `graph_name`, `stats`, `problems`, `metrics`, and `report_path`. The report is self-contained; a consumer needs no access to the graph to read a count.

Density of the simple directed projection is [@eq:density]:

$$
d = \frac{m}{n\,(n-1)},
$$ {#eq:density}

with $n$ projected nodes and $m$ projected directed edges, and $d = 0$ when $n < 2$. Mean degree is [@eq:mean_degree]:

$$
\bar{k} = \frac{2m}{n}.
$$ {#eq:mean_degree}

Triangles are counted on the undirected simple projection; betweenness and degree centrality are computed on the directed simple projection. `top_central_nodes` ranks by betweenness (or by degree centrality when centralities are disabled), truncates to `top_k` (default five), and breaks ties by node identifier, so equal scores have one deterministic order.

::: {.proposition #prop:deterministic_ranking title="Deterministic ranking"}
For a fixed document, fixed metric settings and a fixed library version, `compute_metrics` is a pure function: it constructs no random state, iterates nodes in record order, and applies a total order to the ranking via the pair $(-\text{score}, \text{id})$. The written report is therefore byte-stable for those inputs, and any change in the report is attributable to a change in the graph, the settings or the library.
:::

[@prop:deterministic_ranking] is what makes the report usable as a contract rather than a log. It does not claim portability across library versions: `networkx` algorithms and their floating-point results may change.

[@tbl:report_blocks] summarizes the report schema. The `problems` block is the validity verdict; a report can be written for an invalid document, and consumers such as the `analyze` command exit nonzero when the list is non-empty.

| Block | Keys | Consumer |
|---|---|---|
| `graph_name` | document name | report readers, status comparison |
| `stats` | record and projected counts, statement counts, relation and node-type counts, density, component count | dashboard, status comparison |
| `problems` | structural problems from `validate_graph` | `analyze` exit code, packaging gate |
| `metrics` | projected node and edge counts, density, weak and strong components, mean degree, triangles, centralities, `top_central_nodes` | manuscript tokens, figures, dashboard, status comparison |
: The analysis report schema, with the consumer of each block. {#tbl:report_blocks}

## Manuscript hydration contract

`generate_variables(config_path, require_analysis_outputs=True)` reads the configuration and report and returns a flat token map. Strict mode raises `FileNotFoundError` on a missing or malformed report; draft mode substitutes `N/A`. Configuration tokens come from `config.yaml`; the configuration hash is the first 16 hexadecimal characters of its SHA-256; `GENERATION_TIMESTAMP` honors `SOURCE_DATE_EPOCH`.

`write_resolved_manuscript` copies only `NN_*.md` chapters, substitutes known tokens, and rewrites the two relative paths that change between `docs/manuscript/` and `output/manuscript/`. Unresolved tokens stay visible and are returned per file. A regression test fails when a chapter uses a token the generator does not emit — the T1 control: prose cannot acquire a value with no producer.
