# Operations and Failure Modes {#sec:operations}

## Entry points and ordering

Two entry points wrap the same functions. The `daf-okn` command line exposes `pull list`, `pull snapshot`, `pull query`, `export`, `analyze`, `status`, `stack-health`, `visualize`, `package`, `join`, `explain-join`, `bundle-rdf` and `lakefs-cognitive`. The scripts under `scripts/` are the research workflow: `10_research_workflow.py` chains `pull_registry`, `export_cognitive`, `analyze_graph` and `visualize` in process, and the remaining scripts expose one stage each. Nothing experimental lives only in a script.

The workflow order is fixed because the artifacts are consumed in that order. `pull_registry` snapshots the catalog to `output/data/registry_snapshot.yaml`. `export_cognitive` converts a vault to `output/data/cognitive_kg.json` and is skipped by design when no vault root is configured (`--cognitive-repo` or `DAF_OKN_COGNITIVE_REPO`). `analyze_graph` writes `output/data/graph_report.json`. `visualize` renders the catalog bar chart and, when a graph was analyzed, the network figure. Packaging, manuscript hydration and the provenance receipt are separate invocations, so a reader can re-run one link without pretending the whole chain ran.

Exit codes are part of the interface. `analyze` returns 1 when the report's `problems` list is non-empty, even though the report is written. `status` returns 1 unless its observation is `pass`. `package` prints each problem and returns 1. `bundle-rdf --check` returns 1 when verification finds errors. A skipped export stage is exit 0: skipping is declared behavior, not failure.

## Capture, replay, and explanation

::: {.definition #def:capture title="Capture"}
A capture is a directory written by `daf-okn join` containing the exact SPARQL queries issued, the exact response bytes for each batch, the stored join query and both result files, plus a JSON manifest that records the endpoint, the named graphs, the ordered batch catalog and a SHA-256 for every hashed artifact. Schema 3 is current; schemas 1 and 2 remain replayable under their own contracts.
:::

`analysis/cross_graph.py` fixes the cognitive-to-OBO path: the local `cognitive-kb` graph, the Federation endpoint, the `identifier-mappings` and `ubergraph` graphs, `skos:exactMatch` mappings and `rdfs:label` labels. Batches hold at most 100 distinct subjects; responses are capped at 4 MiB; rows may not introduce subjects, predicates or graphs outside the declared inventory; offline evaluation rejects `SERVICE` and dataset-loading clauses, so local data cannot prepopulate a remote stage.

Replay re-derives every required batch, count and artifact from the manifest and compares the recomputed result bytes; it always writes to a new output directory. This is the T4 control: what was observed stays checkable after the endpoint changes, to the extent that the manifest itself is trusted ([@sec:limitations]).

`daf-okn explain-join` adds a separate, offline explanation profile (`cognitive-obo-join-support-1`). It reads the local export, the join query and a verified schema-3 capture and writes exactly three siblings: `join-support.json`, `join-support.md` and `support-manifest.json`. Each group records its seven scalar values, the original row indices bound to the result-file hash, an RDF-term hash, and the compatible bindings with their SELECT-bag multiplicity and separate local and remote support. Inputs are capped at 32 MiB; the projection covers at most 10,000 SELECT rows and 50,000 raw occurrences. `--check` recomputes every output byte and the exact inventory without writing.

::: {#fig:capture_state}

```mermaid
stateDiagram-v2
  [*] --> Capture
  Capture --> Verify: replay
  Verify --> Explain: verified inputs
  Explain --> Check: --check
  Check --> [*]
  Verify --> Refuse: digest or inventory mismatch
  Refuse --> [*]
```
<!-- alt: A capture is verified by replay, verified inputs feed an offline explanation, and a check step recomputes it; a digest or inventory mismatch ends in refusal instead of producing support. -->

*Custody states: capture, byte-verified replay, offline explanation, and byte-for-byte recheck; a mismatch is a terminal refusal, not a degraded explanation.*

:::

[@fig:capture_state] shows why explanation is a separate profile rather than a flag on capture: it refuses historical schemas 1 and 2 outright, and it never rewrites existing capture or result bytes.

## Contribution packaging and the write gate

::: {.definition #def:admissible_package title="Admissible package"}
A contribution package is admissible when the document has no structural problem in the sense of [@def:structural_problem], the registry shortname matches `[a-z][a-z0-9-]*`, every output destination resolves inside the requested output directory, no two destinations alias the same physical file, and the RDF serializer reports no diagnostics. An invalid shortname, an escaping destination or an aliasing destination prevents all writes; other diagnostics still produce an inspectable package marked "do not upload".
:::

`validate_package` (`src/daf_okn/core/contribute.py`) decides admissibility under [@def:admissible_package] and builds the package in a fixed order: document validation, entry completeness (contacts with an email, homepage, description), shortname syntax, destination containment and aliasing, then RDF serialization diagnostics. It writes `<shortname>.<fmt>` in the named graph `https://purl.org/okn/frink/kg/<shortname>`, a registry entry at `registry/docs/registry/kgs/<shortname>.md`, and `checklist.md`. Supported formats are N-Quads (default), N-Triples, Turtle, TriG and JSON-LD; N-Triples and N-Quads output is sorted line by line and carries no timestamps, so equal input yields equal bytes. Serialization uses SKOS [@skos2009], Dublin Core and schema.org terms, with document IRIs under `page/` and topic IRIs under `concept/`.

The registry entry frontmatter is limited to the fields the upstream registry documents: `template`, `shortname`, `title`, `description`, `stats`, `homepage`, optional `funding`, `frink-options` with `lakefs-repo` and `documentation-path`, and `contacts`. `sparql` and `tpf` are deliberately never written, because the registry asks contributors to omit them until the endpoints exist.

::: {#fig:package_gate}

```mermaid
flowchart TD
  G["graph document"] --> V["validate_graph"]
  V --> S{"shortname matches pattern"}
  S -->|no| R["no writes, problems returned"]
  S -->|yes| D{"destinations inside output and distinct"}
  D -->|no| R
  D -->|yes| W["serialize graph, entry, checklist"]
  W --> Q{"serializer diagnostics empty"}
  Q -->|yes| OK["admissible package"]
  Q -->|no| DR["diagnostic draft, nonzero exit"]
```
<!-- alt: A graph document is validated; a bad shortname or an escaping or aliased destination stops all writes, while serializer diagnostics still produce a draft marked for no upload. -->

*The write gate: two early refusals that write nothing, and one diagnostic path that writes an explicitly marked draft.*

:::

[@fig:package_gate] separates refusal from diagnosis, and the distinction is deliberate: a path that could write outside the requested directory is a safety failure, while a missing contact is a content problem an author can inspect and fix.

The canonical path for the `cognitive-kb` submission uses `bundle-rdf` instead. `src/daf_okn/core/rdf_submission.py` verifies a manifest that binds the canonical Turtle and N-Quads exports, the license, the registry entry, the documented review files, the query files, `pyproject.toml`, `uv.lock`, `.python-version`, and the static Python import closure rooted at the exporter. Both RDF files must parse, describe the same triples and use only the designated named graph; verification repeats export validation after hash checking, because hashes alone cannot approve divergent RDF. `lakefs-cognitive` then checks or stages the verified object against `repository.okn.us` on branch `develop`, with a 64 MiB object bound, and requires an explicit `--stage` before any commit.

## Failure modes and operator response

[@tbl:failure_modes] maps the conditions an operator meets to their detection and effect. Two properties are consistent across the table: failures are typed (`RegistryError`, `ValueError`, `FileNotFoundError` or a nonzero exit) rather than printed warnings, and no failure silently substitutes a plausible value.

| Condition | Detection | Effect |
|---|---|---|
| Endpoint returns HTTP ≥ 400 | `RegistryError` with `status` | command fails; no artifact written by that call |
| Endpoint returns non-JSON or non-object JSON | `RegistryError` from payload parsing | same |
| Catalog file has no `kgs` list | `RegistryError` from `parse_kgs_yaml` | snapshot and listing fail |
| SPARQL term malformed or role ambiguous | `ValueError` in `bindings_to_graph` | import fails; no partial graph |
| Graph has a structural problem | `validate_graph`, reported in `problems` | `analyze` exits 1; `package` refuses |
| Analysis report absent in strict mode | `FileNotFoundError` | hydration fails; draft mode shows `N/A` |
| Token used in prose without a producer | regression test over `docs/manuscript/*.md` | test fails |
| Shortname invalid, destination escaping or aliasing | `validate_package` pre-write checks | no package files written |
| Serializer diagnostics present | `graph_to_rdf_diagnostics` | diagnostic draft; nonzero exit |
| Response above 4 MiB, manifest above 8 MiB, or support inputs above 32 MiB | bounded readers | capture or explanation fails |
| Replay digest or inventory mismatch | manifest comparison | replay refuses; new directory only |
: Failure conditions, the mechanism that detects them, and the effect on artifacts and exit status. {#tbl:failure_modes}

The `status` command observes an existing graph and optional report: it hashes the bytes read, re-parses the graph, re-runs the invariants, and recomputes the report fields for JSON-normalized comparison. It reports `native_gate` as `not_run`, `sidecar` and `registry_acceptance` as `not_checked`, so a passing observation is never mistaken for a repository gate or external acceptance.
