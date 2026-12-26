# docs/ — Project Documentation

Use the [quickstart](quickstart.md) to install daf-okn, verify the checkout, and
run the research workflow. The [artifact inventory](output_inventory.md) maps
generated files to their producers. The [full documentation index](documentation-index.md)
lists the API, guide and release pages.

- [OKN workflow guides](okn/README.md) cover catalog access, graph methods, and contribution. The [registry capture index](okn/INDEX.md) records the upstream references.
- [Manuscript source](manuscript/README.md) lists the ordered sections, configuration, and bibliography.
- [Rendering guide](rendering_pipeline.md) covers evidence generation, hydration, and PDF/HTML validation.
- [Standalone guide](standalone.md) records publication metadata and post-fork changes.

## Contents

| File | Purpose | Audience |
|---|---|---|
| [`agent_instructions.md`](agent_instructions.md) | 7 hard rules for AI agents; verification checklist | AI agents, all developers |
| [`architecture.md`](architecture.md) | Layer table, dependency direction, forbidden patterns, how-to-add-a-capability | Developers |
| [`stack-integration.md`](stack-integration.md) | Local artifact status, read-only stack roster membership, Sidecar foothold and separate native acceptance evidence | Stack consumers, agents |
| [`testing_philosophy.md`](testing_philosophy.md) | Zero-mock policy, test-file inventory, coverage mechanics, the gate-vs-exit-code rule (live counts → `uv run pytest tests/ --collect-only -q`) | Developers, testers |
| [`rendering_pipeline.md`](rendering_pipeline.md) | Research workflow; manuscript variables; rendering notes; config.yaml controls | Content authors, developers |
| [`style_guide.md`](style_guide.md) | 7 rules: Zero-Mock, Module Layering, Thin Orchestrator, Show-Not-Tell, Explicit Paths, Type Hints, Error Messages | Developers |
| [`syntax_guide.md`](syntax_guide.md) | Markdown links, LaTeX refs, all `{{VARIABLE}}` tokens, figure label registry | Content authors |
| [`output_conventions.md`](output_conventions.md) | Output directory layout, what's disposable, regeneration rules | Developers |
| [`output_inventory.md`](output_inventory.md) | Full pipeline artifact inventory (generator + stage) | Developers |
| [`forking_guide.md`](forking_guide.md) | Fork workflow and drift-check guidance | Developers, agents |
| [`troubleshooting.md`](troubleshooting.md) | Diagnosed failures incl. unresolved tokens and "PASSED but 0 tests", with fix commands | Developers |
| [`quickstart.md`](quickstart.md) | Minimal run commands to first deliverable | New users |
| [`faq.md`](faq.md) | Recurring questions: architecture, testing, manuscript | All |
| [`AGENTS.md`](AGENTS.md) | Technical index of this `docs/` folder; verification commands | Developers, agents |

## Quick Navigation

### Before Modifying Any Code

1. Read **[Agent Instructions](agent_instructions.md)** — 7 rules and the verification checklist
2. Read **[Architecture](architecture.md)** — understand layer boundaries before touching file structure
3. Read **[Testing Philosophy](testing_philosophy.md)** — understand zero-mock constraint before writing tests

### Before Editing Manuscript Files

1. Read **[Rendering Pipeline](rendering_pipeline.md)** — understand the research workflow and how manuscript variables are produced
2. Read **[Syntax Guide](syntax_guide.md)** — complete `{{VARIABLE}}` token list and figure label registry

### Before Writing Source Code

1. Read **[Style Guide](style_guide.md)** — 7 rules covering mocks, imports, error messages, type hints

## Using this project as a reference

`daf-okn` keeps its layers separated so each part can be read, tested, and
forked independently. Mirror these invariants when building a
new project — they are what the repo's gates enforce:

| Invariant | Where it's taught | How it's enforced |
|---|---|---|
| Thin-orchestrator: `scripts/` only I/O + orchestration, logic in `src/daf_okn/` | [`architecture.md`](architecture.md), [`style_guide.md`](style_guide.md) | code review |
| Zero mocks: real data, `tmp_path`, injected session stubs | [`testing_philosophy.md`](testing_philosophy.md) | `grep -rn "unittest.mock\|MagicMock\|@patch" --include='*.py' tests/` |
| ≥90% project coverage on `src/` | [`testing_philosophy.md`](testing_philosophy.md) | `bash scripts/gate.sh` (`fail_under = 90`, branch coverage) |
| `docs/manuscript/config.yaml` declares every `{{TOKEN}}` | [`rendering_pipeline.md`](rendering_pipeline.md), [`syntax_guide.md`](syntax_guide.md) | `test_all_manuscript_tokens_are_generated` |
| Deterministic outputs (fixed seeds); everything in `output/` regeneratable | [`output_conventions.md`](output_conventions.md) | reproducibility checks |

**Prerequisite to know:** the gate is `bash scripts/gate.sh` — `ruff check .`,
`mypy -p daf_okn`, then pytest with the 90% branch-coverage floor. A green exit
with 0 collected tests is not a pass. See [`troubleshooting.md`](troubleshooting.md).

## Verification Commands

```bash
# Full gate: ruff, mypy, then pytest with the 90% branch-coverage floor
bash scripts/gate.sh

# Test and coverage check alone
uv run pytest tests/ \
    --cov=src --cov-fail-under=90 -q

# No mocks in tests/
grep -rn "unittest.mock\|MagicMock\|@patch" --include='*.py' tests/ || echo "Clean"
```

## See Also

- [../AGENTS.md](../AGENTS.md) — Full project documentation (API reference, known issues, complete directory map)
- [../README.md](../README.md) — Project quick start
- [manuscript/AGENTS.md](manuscript/AGENTS.md) — Manuscript directory rules and `{{VARIABLE}}` protocol
- [output_conventions.md](output_conventions.md) — Output directory structure and regeneration
