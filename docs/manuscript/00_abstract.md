# Abstract {#sec:abstract}

**DAF-OKN: Open Knowledge Network Pull, Analyze, Visualize, Contribute.** `daf-okn` is a Python package and command line for the [Open Knowledge Network (OKN)](https://okn.us/). This report describes version {{CONFIG_VERSION}} as implemented: a registry client for `kgs.yaml` metadata and the per-graph, federation, VoID, TPF and embeddings services behind [registry.okn.us](https://registry.okn.us/); a typed graph document that preserves RDF term identity when SPARQL results are imported; a measurement pass whose JSON report is the only source of the manuscript's numbers; custody-first paths for cross-graph capture, replay and offline explanation; and a contribution gate that writes registry-ready RDF, an entry draft and a checklist only when destinations and graph structure pass validation.

The design target is agreement between artifacts rather than any single stage: [@sec:scope] states the definitions and threat model, [@sec:architecture] the contracts, [@sec:operations] the refusal behavior, and [@sec:evidence] the evidence for each claim.

Every quantitative statement here is a generated variable. The analysis report records {{NODE_COUNT}} projected nodes and {{EDGE_COUNT}} directed edges at density {{DENSITY_PCT}}%, {{WEAKLY_CONNECTED_COMPONENTS}} weakly and {{STRONGLY_CONNECTED_COMPONENTS}} strongly connected components, mean degree {{MEAN_DEGREE}}, {{TRIANGLE_COUNT}} triangles, and top central node `{{TOP_NODE_LABEL}}` with centrality score {{TOP_NODE_CENTRALITY}} (betweenness by default, or degree centrality when `--no-centrality` ranks the report). These values are hydrated from `output/data/graph_report.json`; without that report, the renderer substitutes explicit N/A sentinels.

**Keywords:** {{CONFIG_KEYWORDS}}
