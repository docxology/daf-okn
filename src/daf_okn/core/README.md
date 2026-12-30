# Graph core and registry interfaces

[`GraphDocument`](graph.py) is the interchange model used by analysis, figures,
the dashboard, and local contribution packaging. Call `GraphDocument.load_json`
to load a saved graph and [`validate_graph`](invariants.py) to check its structure.

| Task | Modules |
| --- | --- |
| Read a saved registry catalog or query OKN | [`registry.py`](registry.py) |
| Export a Markdown vault | [`cognitive_adapter.py`](cognitive_adapter.py) |
| Serialize and package RDF | [`rdf.py`](rdf.py), [`contribute.py`](contribute.py), [`rdf_submission.py`](rdf_submission.py) |
| Inspect mapping and join evidence | [`alignment.py`](alignment.py), [`join_evidence.py`](join_evidence.py), [`join_report.py`](join_report.py) |
| Generate manuscript values or API reference | [`manuscript_variables.py`](manuscript_variables.py), [`documentation.py`](documentation.py) |

[`write_resolved_manuscript`](manuscript_variables.py) hydrates the numbered
chapters and the compliance summary. It links Mermaid references to each
diagram’s enclosing Div so they work in both PDF and HTML.

The [fixture walkthrough](../../../README.md#quickstart) exercises the local
graph path. See [graph methods](../../../docs/okn/graph-methods.md) for the
distinction between original edge records and analytical projections.
