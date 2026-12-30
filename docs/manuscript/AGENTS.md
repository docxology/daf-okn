---
title: "Manuscript directory: daf_okn"
type: "manuscript_guide"
version: "0.3.0"
---

# Manuscript (`docs/manuscript/`)

Repository-wide agent rules live in [`../agent_instructions.md`](../agent_instructions.md). This file covers **manuscript-specific** editing: file roles, the `{{TOKEN}}` protocol, the figure protocol, and what to change when analysis behavior changes.

## File inventory

| File | Role | Tokens | Labels |
|---|---|---|---|
| `00_abstract.md` | Abstract; the claim, the threat model reference, the hydrated result sentence | graph tokens, `CONFIG_KEYWORDS` | `sec:abstract` |
| `01_scope_and_definitions.md` | OKN context, engineering problem, threat model, definitions, propositions, reading guide | none | `sec:scope`, `def:graph_document`, `def:statement`, `def:projection`, `def:structural_problem`, `prop:record_partition`, `eq:record_partition` |
| `02_architecture_and_contract.md` | Layers, registry client, term-preserving import, measurement and report contract, hydration | none | `sec:architecture`, `eq:density`, `eq:mean_degree`, `prop:deterministic_ranking`, `fig:pipeline_stages`, `fig:identity_projection`, `tbl:client_surfaces`, `tbl:report_blocks` |
| `03_operations_and_failure_modes.md` | Entry points, capture/replay/explanation, contribution gate, failure table | none | `sec:operations`, `def:capture`, `def:admissible_package`, `fig:capture_state`, `fig:package_gate`, `tbl:failure_modes` |
| `04_evidence_and_verification.md` | Measured quantities, environment, artifact chain, verification and its limits | all result tokens, `CONFIG_TITLE`, `CONFIG_VERSION`, `CONFIG_FIRST_AUTHOR`, `CONFIG_HASH`, `GENERATION_TIMESTAMP`, runtime tokens | `sec:evidence`, `tbl:graph_metrics`, `tbl:environment`, `fig:artifact_chain` |
| `05_limitations_and_discussion.md` | Explicit limits and what the pattern does and does not transfer | none | `sec:limitations` |
| `06_glossary.md` | Fixed terminology | none | `sec:glossary` |
| `standard_compliance_summary.md` | Public repository standard and verification files | none | `sec:compliance` |
| `99_references.md` | Bibliography anchor for the pinned renderer | none | `sec:references` |
| `config.yaml` | Paper metadata + the `variables:` reference map | — | — |
| `config.yaml.example` | Copyable example configuration | — | — |
| `preamble.md` | LaTeX preamble block for the PDF route | — | — |
| `references.bib` | Bibliography | — | — |
| `figure_registry.json` | Registry consumed by the template's HTML accessibility check; empty because every figure is authored Mermaid | — | — |
| `SYNTAX.md` | Label and token registry | — | — |
| `README.md` | Human quick reference | — | — |
| `AGENTS.md` | This file | — | — |

## `{{TOKEN}}` protocol

Numeric values from analysis outputs **must** use `{{TOKEN}}` syntax (uppercase; registry in [`SYNTAX.md`](SYNTAX.md)). Hardcoding a value that changes when the pipeline re-runs is the primary cause of inaccurate manuscripts and a policy violation here: strict hydration fails on a missing report, and draft mode renders `N/A` sentinels instead of invented values.

The pipeline:

1. `scripts/10_research_workflow.py` runs pull → export → analyze → visualize and writes `output/data/graph_report.json`.
2. `scripts/z_generate_manuscript_variables.py` calls `src/daf_okn/core/manuscript_variables.py::generate_variables()` (reads `docs/manuscript/config.yaml` + the report; strict mode requires the report, `--allow-draft` substitutes `N/A`).
3. The script writes `output/data/manuscript_variables.json`.
4. `write_resolved_manuscript()` writes the `NN_*.md` chapters and `standard_compliance_summary.md` with tokens resolved to `output/manuscript/` (a token missing from the map stays visible and is reported; documentation files are not copied). Render those copies per [`../rendering_pipeline.md`](../rendering_pipeline.md).

Adding a token: emit it from `generate_variables()`, add it to the `variables:` map in `config.yaml` and to `SYNTAX.md`, then use it. `tests/core/test_manuscript_variables.py::test_all_manuscript_tokens_are_generated` fails CI on a token the generator does not produce.

Detect unresolved tokens in a rendered tree:

```bash
grep -r "{{" output/manuscript/ 2>/dev/null \
  && echo "UNRESOLVED TOKENS — re-run z_generate_manuscript_variables.py" \
  || echo "All tokens resolved"
```

## Construct protocol

- Formalisms: `::: {.definition #def:label title="..."}` … `:::`, `{.proposition}`; reference with `[@def:label]` / `[@prop:label]`. Never type a number.
- Equations: standalone `$$` block with `{#eq:label}` on the closing line; reference with `[@eq:label]`.
- Figures: `::: {#fig:label}` Div containing a `mermaid` fence, an `<!-- alt: ... -->` comment, and a one-line italic caption; reference with `[@fig:label]`. Mermaid figures are authored, not generated, so they render in every enabled edition without an image file.
- Tables: pipe table, caption `: Caption. {#tbl:label}` on the line directly below; reference with `[@tbl:label]`.
- Sections: one H1 per file with `{#sec:...}`; `--number-sections` does the numbering.
- Every label must stay unique and referenced in prose. Adding or moving a block means updating [`SYNTAX.md`](SYNTAX.md) and this inventory.

## Figures from the pipeline

`src/daf_okn/figures/network_figure.py` still writes `output/figures/registry_catalog.png` and `output/figures/cognitive_network.png` during the `visualize` stage. This edition does not embed them. If a future edition does, add an image figure with a stable `{#fig:...}` label, register it in `figure_registry.json` with explicit `alt_text`, and keep the caption self-contained; the HTML renderer fails on a mismatched registry record.

## Section modification protocol

1. Update the code and tests in `src/daf_okn/` and `tests/` first.
2. Regenerate analysis outputs: `uv run --locked --with scipy==1.17.1 python scripts/10_research_workflow.py --cognitive-repo <vault>` (stage 1 needs network; stage 2 needs the vault root; `--graph <file>` analyzes any `GraphDocument` JSON without stage 2).
3. Regenerate variables: `uv run python scripts/z_generate_manuscript_variables.py` (or `--allow-draft`).
4. Verify token coverage: `uv run pytest tests/core/test_manuscript_variables.py -q`.
5. Render the resolved chapters in `output/manuscript/` with the pinned template.
6. Check that every label resolves and no literal `{{TOKEN}}` remains.

## RASP conventions

1. No boilerplate closers such as "In summary" unless the section genuinely needs one.
2. Result numbers in `04_evidence_and_verification.md` must match the report schema in `src/daf_okn/analysis/pipeline.py`.
3. Zero fabrication: never write a result number in prose; use tokens. Where the OKN docs are silent, say so (see [`../okn/api-notes.md`](../okn/api-notes.md)) instead of filling the gap.
4. Reference concrete paths: `src/daf_okn/core/registry.py`, `scripts/10_research_workflow.py`.
5. Keep every claim scoped to what the code, tests or observed artifacts establish; label design choices as design choices.

## See also

- [`README.md`](README.md) — quick orientation
- [`SYNTAX.md`](SYNTAX.md) — label and token registries
- [`../rendering_pipeline.md`](../rendering_pipeline.md) — hydration and pinned render
- [`../syntax_guide.md`](../syntax_guide.md) — complete token protocol
- [`../../src/daf_okn/core/manuscript_variables.py`](../../src/daf_okn/core/manuscript_variables.py) — variable computation
- [`../../scripts/z_generate_manuscript_variables.py`](../../scripts/z_generate_manuscript_variables.py) — thin orchestrator
