# Manuscript Syntax Reference (daf_okn)

Project-specific overlay on the canonical [`docs/syntax_guide.md`](../syntax_guide.md), the template's manuscript semantics conventions, and the [hydration and render guide](../rendering_pipeline.md). It records this manuscript's **label registries** and the `{{TOKEN}}` table.

## Citations (Pandoc)

```markdown
[@peng2011reproducible]                          <!-- parenthetical -->
[@sparql2013; @rdf11concepts]                    <!-- multiple -->
@peng2011reproducible argues that...             <!-- narrative -->
```

Every key must exist in [`references.bib`](references.bib). Never write raw `\cite{}`.

## Equations

```markdown
$$
d = \frac{m}{n\,(n-1)},
$$ {#eq:density}
```

Reference as `[@eq:density]`. Labels sit on the closing delimiter line.

| Label | Equation | Source file |
|---|---|---|
| `{#eq:record_partition}` | $m = s + \delta,\; s = p + \pi$ | `01_scope_and_definitions.md` |
| `{#eq:density}` | $d = m / (n(n-1))$ | `02_architecture_and_contract.md` |
| `{#eq:mean_degree}` | $\bar{k} = 2m/n$ | `02_architecture_and_contract.md` |

## Definitions and propositions

Numbered by the template's `formalism.lua` filter; never write the number.

```markdown
::: {.definition #def:label title="Optional title"}
Body.
:::
```

| Label | Kind | Source file |
|---|---|---|
| `{#def:graph_document}` | definition | `01_scope_and_definitions.md` |
| `{#def:statement}` | definition | `01_scope_and_definitions.md` |
| `{#def:projection}` | definition | `01_scope_and_definitions.md` |
| `{#def:structural_problem}` | definition | `01_scope_and_definitions.md` |
| `{#def:capture}` | definition | `03_operations_and_failure_modes.md` |
| `{#def:admissible_package}` | definition | `03_operations_and_failure_modes.md` |
| `{#prop:record_partition}` | proposition | `01_scope_and_definitions.md` |
| `{#prop:deterministic_ranking}` | proposition | `02_architecture_and_contract.md` |

## Figures

Every figure is an authored Mermaid diagram in a fenced Div with an `<!-- alt: ... -->` line and a one-line italic caption. No rendered image file is required.

Use `[@fig:label]` in the same chapter as the diagram. During hydration,
`write_resolved_manuscript` turns these references into descriptive links to
the enclosing Div. Template rasterizes the diagram inside that Div, so its
anchor is stable across PDF and HTML even when the figure counters differ.

````markdown
::: {#fig:label}

```mermaid
flowchart LR
  A["input"] --> B["output"]
```
<!-- alt: One arrow runs from the input to the output. -->

*Caption.*

:::
````

| Label | Content | Source file |
|---|---|---|
| `{#fig:pipeline_stages}` | registry/vault inputs to report, hydration, figures, packaging | `02_architecture_and_contract.md` |
| `{#fig:identity_projection}` | RDF term encodings and the two projections | `02_architecture_and_contract.md` |
| `{#fig:capture_state}` | capture, replay, explanation and recheck states | `03_operations_and_failure_modes.md` |
| `{#fig:package_gate}` | contribution write gate and diagnostic draft | `03_operations_and_failure_modes.md` |
| `{#fig:artifact_chain}` | artifact custody chain to rendered editions | `04_evidence_and_verification.md` |

The pipeline still writes `output/figures/registry_catalog.png` and `output/figures/cognitive_network.png` (`src/daf_okn/figures/network_figure.py`). They are not embedded in this edition; [`figure_registry.json`](figure_registry.json) is therefore empty, and any future image figure must add a registry record with explicit `alt_text`.

## Tables

```markdown
| Quantity | Value |
|---|---|
| Nodes | {{NODE_COUNT}} |

: Caption. {#tbl:label}
```

The caption line follows the table with no blank line. Reference as `[@tbl:label]`.

| Label | Caption summary | Source file |
|---|---|---|
| `{#tbl:client_surfaces}` | registry surfaces, methods, failure contracts | `02_architecture_and_contract.md` |
| `{#tbl:report_blocks}` | analysis report schema and consumers | `02_architecture_and_contract.md` |
| `{#tbl:failure_modes}` | failure conditions, detection, effects | `03_operations_and_failure_modes.md` |
| `{#tbl:graph_metrics}` | measured quantities, tokens, report fields | `04_evidence_and_verification.md` |
| `{#tbl:environment}` | runtime provenance | `04_evidence_and_verification.md` |

## Sections

| File | H1 | Label |
|---|---|---|
| `00_abstract.md` | Abstract | `{#sec:abstract}` |
| `01_scope_and_definitions.md` | Scope, Definitions, and Problem Model | `{#sec:scope}` |
| `02_architecture_and_contract.md` | Architecture and Contract | `{#sec:architecture}` |
| `03_operations_and_failure_modes.md` | Operations and Failure Modes | `{#sec:operations}` |
| `04_evidence_and_verification.md` | Evidence and Verification | `{#sec:evidence}` |
| `05_limitations_and_discussion.md` | Limitations and Discussion | `{#sec:limitations}` |
| `06_glossary.md` | Glossary | `{#sec:glossary}` |
| `standard_compliance_summary.md` | Repository standard compliance summary | `{#sec:compliance}` |
| `99_references.md` | References | `{#sec:references}` |

Assembly is lexicographic; `00_` renders first and `99_` last. Never number headings by hand.

## `{{TOKEN}}` table

Values come from `src/daf_okn/core/manuscript_variables.py::generate_variables()` (config `docs/manuscript/config.yaml` + `output/data/graph_report.json`). The regression test `tests/core/test_manuscript_variables.py::test_all_manuscript_tokens_are_generated` fails on any prose token the generator does not emit.

| Token | Source | Used in |
|---|---|---|
| `{{CONFIG_TITLE}}` | `paper.title` | evidence |
| `{{CONFIG_SUBTITLE}}` | `paper.subtitle` | — |
| `{{CONFIG_VERSION}}` | `paper.version` | evidence |
| `{{CONFIG_FIRST_AUTHOR}}` | `authors[0].name` | evidence |
| `{{CONFIG_KEYWORDS}}` | comma-joined `keywords` | abstract |
| `{{GRAPH_NAME}}` | `graph_report.graph_name` | evidence |
| `{{NODE_COUNT}}` / `{{EDGE_COUNT}}` | `metrics.node_count` / `metrics.edge_count` | abstract, evidence |
| `{{DENSITY_PCT}}` | `metrics.density × 100` | abstract, evidence |
| `{{WEAKLY_CONNECTED_COMPONENTS}}` / `{{STRONGLY_CONNECTED_COMPONENTS}}` | `metrics.*_components` | abstract, evidence |
| `{{MEAN_DEGREE}}` | `metrics.mean_degree` | abstract, evidence |
| `{{TRIANGLE_COUNT}}` | `metrics.triangles` | abstract, evidence |
| `{{TOP_NODE_LABEL}}` / `{{TOP_NODE_CENTRALITY}}` | `metrics.top_central_nodes[0]` | abstract, evidence |
| `{{CONFIG_HASH}}` | SHA-256 of `config.yaml` (truncated) | evidence |
| `{{GENERATION_TIMESTAMP}}` | generation time / `SOURCE_DATE_EPOCH` | evidence |
| `{{PYTHON_VERSION}}` / `{{PLATFORM}}` | runtime | evidence |
| `{{NETWORKX_VERSION}}` / `{{MATPLOTLIB_VERSION}}` | runtime | evidence |

Draft mode (`--allow-draft`) emits `N/A` sentinels. Never hardcode a number the pipeline computes.

## Prose conventions

- No "In summary" or "In conclusion" closers.
- One idea per paragraph; active voice for behavior descriptions.
- Name concrete paths (`src/daf_okn/core/graph.py`), not "the module".
- Every label above is referenced at least once in prose; keep that invariant when adding or moving blocks.

## See also

- [`../syntax_guide.md`](../syntax_guide.md) — complete `{{TOKEN}}` protocol
- [`AGENTS.md`](AGENTS.md) — manuscript editing rules
- [`config.yaml`](config.yaml) — `variables:` reference map
