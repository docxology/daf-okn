# Scope, Definitions, and Problem Model {#sec:scope}

## The OKN fabric from a client's position

The [Open Knowledge Network](https://okn.us/) publishes a federation of domain knowledge graphs behind one shared registry. [registry.okn.us](https://registry.okn.us/) holds the catalog; its single machine-readable metadata file, `kgs.yaml`, listed 45 graph entries in the capture recorded by this repository on 2026-09-25 [@oknregistry2026]. [apps.okn.us](https://apps.okn.us/) serves a dedicated QLever instance per graph [@bast2017qlever], a Federation endpoint that is one large triplestore with a named graph per graph, VoID statistics, triple-pattern fragments [@verborgh2014tpf], and an embeddings service. [repository.okn.us](https://repository.okn.us/) hosts contributed graph files through lakeFS. The endpoint map and the facts quoted here are recorded in [`docs/okn/api-notes.md`](https://github.com/docxology/daf-okn/blob/3d9f3d741d374f88ea61b1c787d7bfc7ad0eb843/docs/okn/api-notes.md).

`daf-okn` consumes these surfaces. It does not deploy QLever or lakeFS, operate the Federation rebuild, or assert anything about a graph that the graph's own data and metadata do not carry. The distinction matters for every claim below: the system is a client, a measurement pass, and a packaging gate.

## The engineering problem

Four jobs recur for a research consumer of this fabric: pull the catalog and query graphs, analyze structural content, visualize results, and contribute a new graph. Each is ordinary software — an HTTP client, a networkx pass, a matplotlib figure, an RDF serializer. The difficulty is that they share one artifact chain, and naive implementations break it invisibly: prose quoting a number no run produced, literal spellings collapsing distinct RDF terms into one node, a complete-looking package that cannot be deployed, a captured assertion that cannot be re-derived.

The system's claim is therefore about the chain, not about breadth: each stage consumes the previous stage's artifact, each artifact has one producer, and every place where the chain can diverge is either a typed refusal or a visible sentinel.

## Threat model

Five failure classes motivate the design.

1. **Prose–data drift (T1).** A report asserts a value no run produced, or a stale value from an earlier run. Addressed by the token contract in [@sec:architecture]: prose references tokens, the generator emits them from the report, and a test fails on a token without a producer.
2. **Term collapse (T2).** An IRI, a blank node and a literal that share a spelling are different RDF terms [@rdf11concepts]; so are `"x"@en` and `"x"@fr`. Importing SPARQL results by string spelling silently merges them. Addressed by the term-encoding rules of `bindings_to_graph`.
3. **Structural invalidity (T3).** Duplicate node identifiers, dangling edge endpoints and self-loops produce plausible-looking metrics and unsubmittable packages. Addressed by `validate_graph` at load and at packaging time.
4. **Unverifiable evidence (T4).** A remote assertion quoted in a report cannot be checked after the endpoint changes. Addressed by capture manifests, byte-level replay, and a separate offline explanation profile.
5. **Overclaim (T5).** Hash consistency, graph validity or metric agreement presented as authenticity, authorship or scientific correctness. Addressed by scoping each check to what it establishes and by recording unassessed dimensions explicitly, as `status` does with its `not_run` and `not_checked` fields.

## Definitions

::: {.definition #def:graph_document title="Graph document"}
A graph document is a triple $G = (N, E, \mu)$ where $N$ is a list of node records, each with an identifier, title, coarse type tag and free-form attributes; $E$ is a list of directed edge records, each with a source identifier, a target identifier, a relation label or full predicate IRI, and an origin tag; and $\mu$ is a metadata mapping. Construction is permissive by design: a document that violates [@def:structural_problem] can be built and then diagnosed.
:::

::: {.definition #def:statement title="Statement and record"}
For an edge record $e = (s, r, t)$, the statement is the triple $\sigma(e) = (s, r, t)$. Two records may denote the same statement, for example when the same predicate is asserted twice with different provenance. The statement set $S(G)$ contains each distinct triple once; the record list $E$ keeps every record.
:::

::: {.definition #def:projection title="Simple projection and multigraph projection"}
The simple projection $P(G)$ is the directed graph on the node identifiers with exactly one edge per ordered pair occurring in $E$. *Parallel records* collapse under $P$. The multigraph projection $M(G)$ keeps every record as a distinct edge keyed by its position in $E$, so parallel predicates and duplicate records remain inspectable.
:::

::: {.definition #def:structural_problem title="Structural problem"}
A structural problem is one of: an empty node identifier, a node identifier registered more than once, an edge endpoint absent from the node set, or a self-loop (an edge whose source equals its target). A document is *valid* when it has no structural problem. Validity is a property of records, not of measurements: a projection can be built from an invalid document, which is why validation runs separately from measurement.
:::

::: {.proposition #prop:record_partition title="Record partition"}
Let $m = |E|$ be the record count, $s = |S(G)|$ the number of distinct statements, and $p = |E(P(G))|$ the number of projected directed edges. Then

$$
m = s + \delta, \qquad s = p + \pi,
$$ {#eq:record_partition}

where $\delta$ counts records repeating an already-present statement and $\pi$ counts distinct statements collapsed by the projection. Both identities are computed directly by `graph_stats` and reported as `duplicate_statement_count` and `parallel_statement_count`.
:::

[@prop:record_partition] and [@eq:record_partition] separate three quantities that a single edge count would conflate: each distinct triple ([@def:statement]) counts once, however many records carry it. A graph with five predicates asserted on one ordered pair among two nodes has five records, five statements, one projected edge, and density $1/2$ under [@eq:density]; reporting only "five edges" would misstate both the projection and the connectivity.

## Scope and reading guide

The report is descriptive and client-side. It does not report a discovery, a benchmark against other toolkits [@hogan2021knowledge], or the upstream services' internals. The formats it emits and consumes are those of the semantic-web stack [@bernerslee2001semantic]: RDF terms, SPARQL results and named graphs.

[@sec:architecture] states the layer, registry, import, report and hydration contracts; [@sec:operations] the execution order, custody paths, contribution gate and failure modes; [@sec:evidence] the measured quantities, provenance, artifact chain and checks; [@sec:limitations] what the system cannot establish; [@sec:glossary] terminology. [@sec:compliance] lists the repository standard and verification files. Citations resolve through [@sec:references]. The abstract in [@sec:abstract] previews the result that [@sec:evidence] substantiates. This edition describes repository commit `3d9f3d741d374f88ea61b1c787d7bfc7ad0eb843` at version {{CONFIG_VERSION}}.
