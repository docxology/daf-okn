# Syntax Guide

This document defines the syntax conventions for documentation and manuscript content inside the daf-okn project. Rules 1–5 are mandatory constraints; sections 6–8 are reference material for common operations.

---

## 1. Markdown Links

Hyperlinks must be informative. Never use placeholder text.

- **BAD**: [this link](https://okn.us/) to see the registry.
- **GOOD**: See the [OKN registry](https://registry.okn.us/).

For internal cross-references, link to the target with informative text. From
`docs/manuscript/`, repository paths are two levels up (`../../src/...`);
prefer a relative link over an absolute URL.
- **BAD**: See `https://github.com/docxology/daf-okn/blob/main/src/daf_okn/core/registry.py`
- **GOOD**: See [`docs/manuscript/SYNTAX.md`](manuscript/SYNTAX.md) for the construct and label registries.

---

## 2. Pandoc-Crossref Cross-References

Inside `docs/manuscript/` files, use Pandoc-crossref `[@label]` syntax for
cross-referencing. **Never** use raw LaTeX `\ref{}` macros in Markdown
source — they would render literally in HTML output and
they bypass Pandoc-crossref's auto-numbering. Never hardcode figure or
table numbers.

- **BAD**: See Table 1 or Figure 2.
- **BAD**: See Table `\ref{tbl:graph_metrics}` or Figure `\ref{fig:pipeline_stages}`.
- **GOOD**: See [@tbl:graph_metrics] or [@fig:pipeline_stages].

### Figure Label Registry

The manuscript's figures are authored Mermaid diagrams in labeled Divs. The
authoritative registry is [`docs/manuscript/SYNTAX.md`](manuscript/SYNTAX.md#figures);
the labels are:

| Label | Source file |
|---|---|
| `{#fig:pipeline_stages}` | `02_architecture_and_contract.md` |
| `{#fig:identity_projection}` | `02_architecture_and_contract.md` |
| `{#fig:capture_state}` | `03_operations_and_failure_modes.md` |
| `{#fig:package_gate}` | `03_operations_and_failure_modes.md` |
| `{#fig:artifact_chain}` | `04_evidence_and_verification.md` |

The workflow still writes `output/figures/registry_catalog.png` and
`output/figures/cognitive_network.png`, but this edition embeds neither, so the
source [`docs/manuscript/figure_registry.json`](manuscript/figure_registry.json)
is empty. An image figure needs a registry record with explicit `alt_text` (see
[section 6](#6-adding-a-new-figure)). The table anchor used in
`04_evidence_and_verification.md` is `{#tbl:graph_metrics}`.

---

## 3. Variable Injection (Madlibs)

When specifying numeric results in the manuscript, use the `{{VARIABLE_NAME}}` syntax. Values are computed by `src/daf_okn/core/manuscript_variables.py::generate_variables()` and written to `output/data/manuscript_variables.json` by the thin orchestrator `scripts/z_generate_manuscript_variables.py`. Never hardcode a number that will change when the underlying graph data changes.

- **BAD**: The graph contains 1,204 nodes.
- **GOOD**: The graph contains `{{NODE_COUNT}}` nodes.

### {{VARIABLE}} Token Reference

> The authoritative list of substitution tokens is the return value of
> `src/daf_okn/core/manuscript_variables.py::generate_variables()`, declared in
> the `variables:` block of `docs/manuscript/config.yaml`. The regression
> test `tests/core/test_manuscript_variables.py::test_all_manuscript_tokens_are_generated`
> reads every `docs/manuscript/*.md` file and fails CI on any token used in prose
> that the generator does not emit. **Treat the generator function — not this
> table — as the single source of truth**.

**CONFIG_* — Derived from `docs/manuscript/config.yaml`**

| Token | Source |
|---|---|
| `{{CONFIG_TITLE}}` | `paper.title` |
| `{{CONFIG_SUBTITLE}}` | `paper.subtitle` |
| `{{CONFIG_VERSION}}` | `paper.version` |
| `{{CONFIG_FIRST_AUTHOR}}` | `authors[0].name` |
| `{{CONFIG_KEYWORDS}}` | `keywords` (comma-joined) |

**GRAPH_* — Derived from `output/data/graph_report.json`**

| Token | Source |
|---|---|
| `{{GRAPH_NAME}}` | `graph_report.graph_name` |
| `{{NODE_COUNT}}` | `graph_report.metrics.node_count` |
| `{{EDGE_COUNT}}` | `graph_report.metrics.edge_count` |
| `{{DENSITY_PCT}}` | `graph_report.metrics.density × 100` |
| `{{WEAKLY_CONNECTED_COMPONENTS}}` | `graph_report.metrics.weakly_connected_components` |
| `{{STRONGLY_CONNECTED_COMPONENTS}}` | `graph_report.metrics.strongly_connected_components` |
| `{{MEAN_DEGREE}}` | `graph_report.metrics.mean_degree` |
| `{{TRIANGLE_COUNT}}` | `graph_report.metrics.triangles` |
| `{{TOP_NODE_LABEL}}` | `graph_report.metrics.top_central_nodes[0][0]` |
| `{{TOP_NODE_CENTRALITY}}` | `graph_report.metrics.top_central_nodes[0][1]` |

**PROVENANCE_* — Computed at generation time**

| Token | Source |
|---|---|
| `{{CONFIG_HASH}}` | SHA-256 of `docs/manuscript/config.yaml` (truncated) |
| `{{GENERATION_TIMESTAMP}}` | Generation time / `SOURCE_DATE_EPOCH` |
| `{{PYTHON_VERSION}}` / `{{PLATFORM}}` | Runtime |
| `{{NETWORKX_VERSION}}` / `{{MATPLOTLIB_VERSION}}` | Runtime |

**Zero-fabrication rule**: result-derived tokens show real values only after
`output/data/graph_report.json` exists (pipeline mode); draft runs
(`--allow-draft`) display `N/A` sentinels.

### Adding a New Variable

1. Add a key/value pair to `generate_variables()` in `src/daf_okn/core/manuscript_variables.py` and declare it in the `variables:` block of `docs/manuscript/config.yaml`.
2. Add a corresponding test assertion in `tests/core/test_manuscript_variables.py` (the live cross-reference test `test_all_manuscript_tokens_are_generated` will catch any gap automatically).
3. Verify it produces a non-empty string: `uv run python scripts/z_generate_manuscript_variables.py && python -c "import json; d=json.load(open('output/data/manuscript_variables.json')); print(d['MY_TOKEN'])"`.
4. Reference it in a manuscript `.md` file as `{{MY_TOKEN}}`.

### Detecting Unresolved Tokens

If a token remains unresolved, the literal `{{TOKEN_NAME}}` will appear in the rendered output. Detect before rendering:

```bash
# Replace <rendered-dir> with wherever your toolchain writes substituted Markdown
grep -r "{{" <rendered-dir>/ 2>/dev/null \
  && echo "UNRESOLVED TOKENS FOUND" || echo "All tokens resolved"
```

---

## 4. Code Blocks

Always tag code blocks with their language identifier. This is required for Pandoc syntax highlighting.

```python
def example() -> bool:
    return True
```

For shell commands:
```bash
uv run pytest tests/ -v
```

For inline code referencing file paths, use single backticks: `src/daf_okn/core/registry.py`

---

## 5. Table Captions (Pandoc)

When writing tables in the manuscript, place the caption below the table using Pandoc syntax. The `\label{}` must be inside the caption line:

```markdown
| Quantity | Value |
|-----------|-----------|
| Nodes     | {{NODE_COUNT}} |
| Edges     | {{EDGE_COUNT}} |

: Structural metrics of the analyzed graph. {#tbl:graph_metrics}
```

Do not use `Table:` prefix — Pandoc infers the type from placement. Do
not hardcode the table number in text; always use `[@tbl:graph_metrics]`.

---

## 6. Adding a New Figure

To add an authored figure to the manuscript:

1. Add a fenced Div with the figure label in the relevant chapter:

   ````markdown
   ::: {#fig:new_label}

   ```mermaid
   flowchart LR
     A["input"] --> B["output"]
   ```
   <!-- alt: One arrow runs from the input to the output. -->

   *Caption stating what the figure shows.*

   :::
   ````

2. Reference it in prose with Pandoc-crossref: `See [@fig:new_label].`
3. Register the label in the figures table of `docs/manuscript/SYNTAX.md` and
   in the chapter inventory of `docs/manuscript/AGENTS.md`.
4. Re-run variable hydration and the pinned render. Every label must resolve
   and be referenced at least once in prose.

To embed a generated PNG instead, add a Pandoc image figure with a stable
`{#fig:...}` label and a `docs/manuscript/figure_registry.json` record whose
`metadata.alt_text` is explicit; the template's HTML renderer fails on a
mismatched registry record. Files under `output/figures/` are disposable, so
track the pipeline step that creates them rather than the image itself.

---

## 7. LaTeX Math in Manuscript

Use `$...$` for inline math and `$$...$$` for display equations. Pandoc converts these to LaTeX automatically.

For numbered, referable equations, put a Pandoc-crossref anchor on the closing
`$$` line:

```markdown
$$
d = \frac{m}{n\,(n-1)},
$$ {#eq:density}
```

Reference it with `[@eq:label]`. The manuscript uses this form throughout:
`01_scope_and_definitions.md` carries `eq:record_partition`, and
`02_architecture_and_contract.md` carries `eq:density` and `eq:mean_degree`.
A LaTeX `\begin{equation}...\label{eq:label}...\end{equation}` block is also
recognised by Pandoc-crossref, but do not mix the two forms.
