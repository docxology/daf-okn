"""Smoke tests for the daf-okn pipeline scripts (network stages excluded).

Scripts that require live OKN network access (``08_connector_search.py``,
``10_research_workflow.py`` stage 1) are only exercised via ``--help`` here;
their logic is covered by the module-level unit suites. Everything runnable
offline (preflight, API reference generation, manuscript-variable hydration,
contribution packaging + provenance receipt) is run end to end.
"""

from __future__ import annotations

import importlib
import json
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest
import requests

PROJECT_ROOT = Path(__file__).resolve().parents[2]

SCRIPTS_DIR = PROJECT_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import generate_api_docs as api_docs_mod  # noqa: E402


def _run(
    # 300s: subprocess startup re-reads all site-packages metadata on cold disk
    script: str,
    *args: str,
    timeout: int = 300,
) -> subprocess.CompletedProcess[str]:
    """Run a scripts/ CLI with the project cwd and captured output."""
    return subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / script), *args],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )


def test_generate_api_docs_writes_reference(tmp_path: Path) -> None:
    """generate_api_docs.py introspects the real daf-okn modules."""
    result = _run("generate_api_docs.py", "--project-root", str(tmp_path))
    assert result.returncode == 0, result.stderr or result.stdout
    api_ref = tmp_path / "output" / "docs" / "api_reference.md"
    assert api_ref.is_file()
    body = api_ref.read_text(encoding="utf-8")
    # The reference must cover the real graph-era modules, not the optimizer era.
    for module_name in (
        "daf_okn.core.graph",
        "daf_okn.core.registry",
        "daf_okn.core.invariants",
        "daf_okn.core.cognitive_adapter",
        "daf_okn.core.contribute",
        "daf_okn.analysis.graph_metrics",
        "daf_okn.analysis.pipeline",
        "daf_okn.figures.network_figure",
        "daf_okn.dashboard.dashboard",
    ):
        assert module_name in body
    assert "OKNRegistry" in body
    assert "run_analysis" in body
    assert "GraphDocument" in body
    assert "gradient_descent" not in body.lower()


def test_preflight_script_passes_with_dependency_stack() -> None:
    """00_preflight.py reports the daf-okn dependency + config checks."""
    result = _run("00_preflight.py")
    assert result.returncode == 0, result.stderr or result.stdout
    assert "[ok] import daf_okn.core.graph" in result.stdout
    assert "[ok] import daf_okn.analysis.pipeline" in result.stdout
    assert "[ok] docs/manuscript/config.yaml parses" in result.stdout


def test_preflight_detects_missing_config(tmp_path: Path) -> None:
    """An empty project root fails preflight on the config check."""
    from importlib import import_module

    preflight = import_module("00_preflight")
    ok, lines = preflight.run_preflight(tmp_path)
    assert not ok
    assert any("docs/manuscript/config.yaml" in line for line in lines)


def test_preflight_enforces_declared_python_floor(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Preflight refuses versions below the package metadata floor."""
    from importlib import import_module

    preflight = import_module("00_preflight")
    metadata = tomllib.loads((PROJECT_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert metadata["project"]["requires-python"] == f">={'.'.join(map(str, preflight.MIN_PYTHON))}"
    monkeypatch.setattr(sys, "version_info", (3, 13, 9, "final", 0))
    ok, lines = preflight.run_preflight(tmp_path)
    assert not ok
    assert "[fail] python 3.13 < required 3.14" in lines


def test_z_generate_manuscript_variables_allow_draft(tmp_path: Path) -> None:
    """Draft mode hydrates the JSON without requiring the graph report."""
    source = tmp_path / "docs" / "manuscript"
    source.mkdir(parents=True)
    (source / "config.yaml").write_text(
        "paper:\n  title: Isolated smoke fixture\n", encoding="utf-8"
    )
    (source / "03_results.md").write_text(
        "Nodes: {{NODE_COUNT}}. ![Graph](../../output/figures/network.png)\n",
        encoding="utf-8",
    )
    result = _run(
        "z_generate_manuscript_variables.py", "--allow-draft", "--project-root", str(tmp_path)
    )
    assert result.returncode == 0, result.stderr or result.stdout
    variables_path = tmp_path / "output" / "data" / "manuscript_variables.json"
    assert variables_path.is_file()
    variables = json.loads(variables_path.read_text(encoding="utf-8"))
    assert set(variables) >= {
        "CONFIG_TITLE",
        "NODE_COUNT",
        "EDGE_COUNT",
        "DENSITY_PCT",
        "TOP_NODE_LABEL",
    }
    assert variables["CONFIG_TITLE"] == "Isolated smoke fixture"
    assert variables["NODE_COUNT"] == "N/A"
    resolved = tmp_path / "output" / "manuscript" / "03_results.md"
    assert resolved.read_text(encoding="utf-8") == (
        "Nodes: N/A. ![Graph](../figures/network.png)\n"
    )


def test_provenance_record_packages_graph(tmp_path: Path) -> None:
    """09_provenance_record.py packages a graph and writes a hashed receipt."""
    graph_path = tmp_path / "testkg.json"
    document = {
        "name": "testkg",
        "nodes": [
            {"id": "n1", "title": "Node One", "node_type": "concept", "attributes": {}},
            {"id": "n2", "title": "Node Two", "node_type": "concept", "attributes": {}},
        ],
        "edges": [
            {
                "source": "n1",
                "target": "n2",
                "relation": "related",
                "origin": "explicit",
            }
        ],
        "metadata": {
            "entry": {
                "shortname": "testkg",
                "title": "Test KG",
                "description": "A two-node test graph.",
                "homepage": "https://example.org/testkg",
                "contacts": [{"label": "Alice", "email": "alice@example.org"}],
            }
        },
    }
    graph_path.write_text(json.dumps(document), encoding="utf-8")
    out_dir = tmp_path / "provenance"
    result = _run("09_provenance_record.py", "--graph", str(graph_path), "--out-dir", str(out_dir))
    assert result.returncode == 0, result.stderr or result.stdout
    receipt_path = out_dir / "provenance_record.json"
    assert receipt_path.is_file()
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    assert receipt["problems"] == []
    assert receipt["graph"] == "testkg"
    artifacts = receipt["artifact_sha256"]
    assert any(name.endswith(".nq") for name in artifacts)
    assert all(len(digest) == 64 for digest in artifacts.values())
    assert (out_dir / "package" / "registry" / "docs" / "registry" / "kgs" / "testkg.md").is_file()


def test_provenance_record_ignores_artifacts_from_previous_run(tmp_path: Path) -> None:
    """A reused output directory reports only the most recent package artifacts."""
    out_dir = tmp_path / "provenance"
    for shortname in ("firstkg", "secondkg"):
        graph_path = tmp_path / f"{shortname}.json"
        document = {
            "name": shortname,
            "nodes": [
                {"id": "n1", "title": "Node One", "node_type": "concept", "attributes": {}},
            ],
            "edges": [],
            "metadata": {
                "entry": {
                    "shortname": shortname,
                    "title": f"{shortname} graph",
                    "description": "Fixture graph.",
                    "homepage": f"https://example.org/{shortname}",
                    "contacts": [{"label": "Alice", "email": "alice@example.org"}],
                }
            },
        }
        graph_path.write_text(json.dumps(document), encoding="utf-8")
        result = _run(
            "09_provenance_record.py", "--graph", str(graph_path), "--out-dir", str(out_dir)
        )
        assert result.returncode == 0, result.stderr or result.stdout

    receipt = json.loads((out_dir / "provenance_record.json").read_text(encoding="utf-8"))
    assert set(receipt["artifact_sha256"]) == {
        "package/checklist.md",
        "package/secondkg.nq",
        "package/registry/docs/registry/kgs/secondkg.md",
    }


def test_pull_registry_list_reads_local_snapshot(tmp_path: Path) -> None:
    """The documented offline recipe lists a local kgs.yaml without network."""
    kgs_path = tmp_path / "kgs.yaml"
    kgs_path.write_text(
        "kgs:\n"
        "  - shortname: biohealth\n"
        "    title: Bio-Health KG\n"
        "    description: Fixture graph.\n",
        encoding="utf-8",
    )
    result = _run("pull_registry.py", "list", "--kgs-path", str(kgs_path), timeout=60)
    assert result.returncode == 0, result.stderr or result.stdout
    assert "biohealth" in result.stdout


def test_provenance_record_writes_receipt_when_validation_returns_early(
    tmp_path: Path,
) -> None:
    """09_provenance_record.py still writes a receipt for invalid shortnames."""
    graph_path = tmp_path / "badkg.json"
    document = {
        "name": "badkg",
        "nodes": [{"id": "n1", "title": "Node One", "node_type": "concept", "attributes": {}}],
        "edges": [],
        "metadata": {
            "entry": {
                "shortname": "../escape",
                "title": "Bad KG",
                "description": "An invalid-shortname fixture.",
                "homepage": "https://example.org/badkg",
                "contacts": [{"label": "Alice", "email": "alice@example.org"}],
            }
        },
    }
    graph_path.write_text(json.dumps(document), encoding="utf-8")
    out_dir = tmp_path / "provenance"
    result = _run("09_provenance_record.py", "--graph", str(graph_path), "--out-dir", str(out_dir))
    assert result.returncode == 1
    assert "Traceback" not in result.stderr
    receipt_path = out_dir / "provenance_record.json"
    assert receipt_path.is_file()
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    assert any("shortname must be" in problem for problem in receipt["problems"])


def test_variable_generation_strict_missing_report_fails(tmp_path: Path) -> None:
    """An isolated incomplete input cannot emit a successful research artifact."""
    (tmp_path / "manuscript").mkdir()
    (tmp_path / "manuscript" / "config.yaml").write_text(
        "paper:\n  title: Missing analysis fixture\n", encoding="utf-8"
    )
    result = _run("z_generate_manuscript_variables.py", "--project-root", str(tmp_path))
    assert result.returncode == 1
    assert not (tmp_path / "output" / "data" / "manuscript_variables.json").exists()


def test_connector_search_help_mentions_registry() -> None:
    """Connector search exposes registry CLI options without making live requests."""
    result = _run("08_connector_search.py", "--help")
    assert result.returncode == 0, result.stderr or result.stdout
    assert "--kgs-path" in result.stdout
    assert "registry" in result.stdout.lower()


class _EmbeddingResponse:
    """Minimal stand-in for a requests response carrying an embeddings payload."""

    status_code = 200

    def __init__(self, payload: dict[str, object]) -> None:
        self._payload = payload

    def json(self) -> dict[str, object]:
        return self._payload


class _TimeoutFirstEmbeddingSession:
    """Stub session: the first keyword times out, the second one succeeds."""

    def __init__(self) -> None:
        self.posts = 0

    def post(
        self, url: str, json: object | None = None, timeout: float | None = None
    ) -> _EmbeddingResponse:
        self.posts += 1
        if self.posts == 1:
            raise requests.Timeout("timed out")
        return _EmbeddingResponse({"results": [{"id": "hit"}]})


def test_connector_search_keeps_going_after_request_failure(tmp_path: Path) -> None:
    """A transport error on one keyword records its error and searches the rest."""
    module = importlib.import_module("08_connector_search")
    kgs_path = tmp_path / "kgs.yaml"
    kgs_path.write_text("kgs:\n  - shortname: biohealth\n", encoding="utf-8")
    registry = module.OKNRegistry(session=_TimeoutFirstEmbeddingSession())

    result = module.run_connector_search(
        registry, ["timeout", "connects"], limit=1, kgs_path=kgs_path
    )

    assert result["graphs_considered"] == ["biohealth"]
    assert result["queries"]["timeout"] == {"error": "timed out"}
    assert result["queries"]["connects"] == [{"id": "hit"}]


def test_research_workflow_help_lists_stages() -> None:
    """10_research_workflow.py exposes the pull -> export -> analyze chain."""
    result = _run("10_research_workflow.py", "--help")
    assert result.returncode == 0, result.stderr or result.stdout
    assert "--cognitive-repo" in result.stdout
    assert "--graph" in result.stdout


def test_run_api_doc_generation_writes_custom_module_subset(tmp_path: Path) -> None:
    """API generation writes to the given root and honors a module subset."""
    project_root = tmp_path / "proj"
    project_root.mkdir(parents=True)
    result = api_docs_mod.run_api_doc_generation(project_root, modules=("daf_okn.core.graph",))
    api_ref = Path(result["api_reference"])
    assert api_ref == project_root / "output" / "docs" / "api_reference.md"
    assert api_ref.is_file()
    body = api_ref.read_text(encoding="utf-8")
    assert "GraphDocument" in body
    assert "OKNRegistry" not in body
