# tests/core/ — core-cluster behavior tests

Mirrors `src/daf_okn/core/` (SUBMODULAR-CODE-2): the graph document model,
the OKN registry client (parsing + query methods), structural invariants,
the cognitive-vault adapter, RDF contribution packaging, manuscript
`{{TOKEN}}` generation, the API-reference builder, project-path resolution,
and the shared runtime helpers. See [`../AGENTS.md`](../AGENTS.md) for the
testing contract.

[`test_manuscript_variables.py`](test_manuscript_variables.py) checks that
hydration includes the compliance summary and resolves local Mermaid references
without rewriting code examples or ordinary figure citations.
