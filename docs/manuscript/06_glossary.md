# Glossary {#sec:glossary}

**Edge record.** One entry in a graph document's edge list, carrying source, target, relation and origin. Several records may denote one statement.

**Statement.** A distinct `(source, relation, target)` triple, independent of origin and repetition; statement, record and projected-edge counts are related by [@eq:record_partition].

**Projection.** A networkx representation of a document. The *simple projection* keeps one directed edge per ordered pair and is the input to density, connectivity and centrality; the *multigraph projection* keeps every record keyed by position.

**Invariant.** A structural condition checked on records rather than measurements: non-empty identifiers, unique identifiers, present edge endpoints and no self-loops. A document either satisfies all of them or has a listed problem ([@def:structural_problem]).

**Capture.** A directory of exact queries, response bytes and a hash manifest produced by `daf-okn join` ([@def:capture]). Replay re-derives results from a capture; explanation projects support evidence from a verified capture without contacting an endpoint.

**Manifest.** A JSON record binding artifact names to SHA-256 digests plus its profile's schema and provenance fields. It establishes consistency when trusted, not authenticity.

**Bundle.** The canonical RDF submission directory: Turtle and N-Quads exports of one named graph, the registry entry, the documented review and query files, and a manifest covering the declared file profile. Additional payload files are rejected even when hashed.

**Evidence profile.** A named, versioned contract for an output format — capture schema 3, the canonical export profile, the join-support profile — versioned separately because fields and admission rules change independently.

**Token.** An uppercase placeholder delimited by double braces in a chapter. Every token must be emitted by `generate_variables`; a token without a producer fails the regression test ([@sec:architecture]).

**Hydration.** Substituting tokens in chapter copies under `output/manuscript/`. Strict hydration requires the analysis report; draft hydration substitutes `N/A` and leaves unknown tokens visible.

**Diagnostic draft.** A contribution package written after a content or serializer problem. It is explicitly marked as not for upload; unlike a path-safety refusal, it preserves inspectable output.

**Artifact status.** The read-only observation emitted by `daf-okn status`: hashes of the bytes read, structural problems, an optional report comparison, and explicit `not_run` or `not_checked` fields for every dimension it did not assess.
