# Core module guide

Read the [package contract](../AGENTS.md) and [module map](README.md).

- Keep graph representation and invariant checks in [`graph.py`](graph.py) and
  [`invariants.py`](invariants.py). Preserve the distinction between statement
  records and their NetworkX projections.
- Keep catalog I/O in [`OKNRegistry`](registry.py). Use a saved catalog for an
  offline example and put file or network I/O behind explicit calls.
- Use the existing RDF and contribution helpers for local packages. See the
  [workflow guide](../../../docs/okn/README.md) for capture and review procedures.
- Preserve the [authored figure labels](../../../docs/manuscript/SYNTAX.md#figures)
  during hydration. Only references to Mermaid diagrams in the same chapter
  become descriptive links.
- Verify changes with [core tests](../../../tests/core/README.md) and the
  [package gate](../../../docs/quickstart.md#run-the-test-suite).
