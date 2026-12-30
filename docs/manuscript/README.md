# `daf_okn` Manuscript — OKN Pull, Analyze, Visualize, Contribute

The manuscript is a technical report on the implemented `daf-okn` system. It
records the registry client, the graph-document contract, measurement, custody
of captured evidence, the contribution gate and the manuscript-variable
protocol, and it reports the cognitive-graph case study through generated
tokens. DAF-OKN derives the measured values from the graph analysis report and
writes resolved chapters under `output/manuscript/`. Follow the
[pinned rendering guide](../rendering_pipeline.md) to build and validate the
PDF and HTML.

## Sections

- [`00_abstract.md`](00_abstract.md): claim, section map, hydrated result sentence.
- [`01_scope_and_definitions.md`](01_scope_and_definitions.md): OKN context, engineering problem, threat model, definitions and propositions.
- [`02_architecture_and_contract.md`](02_architecture_and_contract.md): layers, registry client, term-preserving import, report contract, hydration.
- [`03_operations_and_failure_modes.md`](03_operations_and_failure_modes.md): entry points, capture/replay/explanation, contribution gate, failure table.
- [`04_evidence_and_verification.md`](04_evidence_and_verification.md): measured quantities, runtime provenance, artifact chain, checks and their limits.
- [`05_limitations_and_discussion.md`](05_limitations_and_discussion.md): explicit limits; what the contract pattern does and does not transfer.
- [`06_glossary.md`](06_glossary.md): fixed terminology.
- [`standard_compliance_summary.md`](standard_compliance_summary.md) records the repository standard and accompanies the numbered chapters during hydration.
- [`99_references.md`](99_references.md): citation list generated from [`references.bib`](references.bib).

Every figure is an authored Mermaid diagram inside a labeled Div with an
authored alternative; no figure image is required to render the report.

## AI agent directives

An AI agent editing prose **must** read [`AGENTS.md`](AGENTS.md) first: it
defines the token protocol, the construct protocol, and the zero-fabrication
rule.

## See also

- [`SYNTAX.md`](SYNTAX.md) — construct and token registries.
- [`figure_registry.json`](figure_registry.json) — registry for any future generated image figure (currently empty).
- [`config.yaml`](config.yaml) — paper metadata and the `variables:` reference map.
- [`../syntax_guide.md`](../syntax_guide.md) — complete token protocol.
- [`../../AGENTS.md`](../../AGENTS.md) — project agent rules.

## Canonical fallback

A uniform `pandoc … [0-9][0-9]_*.md` fallback is not available for this
manuscript. The numbered chapters carry `{{…}}` variables that
`scripts/z_generate_manuscript_variables.py` resolves from `config.yaml` and
`output/data/graph_report.json` into `output/manuscript/`; running Pandoc on the
raw chapters leaves those variables literal. `filters/mermaid.lua` and
`filters/formalism.lua` are vendored for the pinned template path. Use the
template build path below.

## Render

The numbered chapters must be hydrated from the analysis report before they are
rendered; running Pandoc on the raw chapters leaves their `{{…}}` variables
literal. From the `daf-okn` checkout, resolve them with the strict workflow:

```bash
uv run python scripts/z_generate_manuscript_variables.py
```

Then render and validate from the pinned Template checkout described in
[the rendering guide](../rendering_pipeline.md), with `daf_okn_root` set to the
absolute path of this checkout:

```bash
git clone https://github.com/docxology/template.git
cd template
git checkout --detach 5b3b6a1a2776081ba4a51c85a334b9bd4b985b96
export UV_PYTHON=3.14.10
uv sync --locked --no-dev
unset NODE_OPTIONS NODE_PATH
npm ci
mkdir -p projects/working
ln -s "$daf_okn_root" projects/working/daf-okn
uv run --no-sync python scripts/pipeline/stage_03_render.py --project working/daf-okn --skip-manuscript-hydration
(cd "$daf_okn_root" && uv run python docs/manuscript/scripts/build_figure_registry.py)
uv run --no-sync python scripts/pipeline/stage_03_render.py --project working/daf-okn --skip-manuscript-hydration
uv run --no-sync python scripts/pipeline/stage_04_validate.py --project working/daf-okn
```

The render passes read the resolved chapters under `output/manuscript/`; the
registry step between them records the rendered Mermaid PNGs.

## Template build pin

Use `docxology/template` at `5b3b6a1a2776081ba4a51c85a334b9bd4b985b96`
for development. The archival renderer `8b2af45ba858e8419e1d9452610c261344ee8e6c`
leaves the diagrams as Mermaid code in HTML. Register this repository's candidate as
`projects/working/daf-okn` and run the manuscript stages from the
template root.


## Reproducible render notes

- `docs/manuscript/scripts/build_figure_registry.py` derives the validation
  figure registry from the labeled figure blocks and rendered PNGs. It is
  run between the two render passes.
- Template reads the fenced LaTeX block in `docs/manuscript/preamble.md` and
  applies its default 0.75-inch margins.
- Use Node 24 and the npm version in Template’s `package.json`. Puppeteer needs
  Chrome to render the diagrams. Check the combined HTML and chapter pages
  for images and working links to the diagrams.
