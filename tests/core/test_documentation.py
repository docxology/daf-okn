#!/usr/bin/env python3
"""Tests for documentation generation helpers."""

from __future__ import annotations

import inspect
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import daf_okn  # noqa: E402
from daf_okn.core.documentation import (  # noqa: E402
    _DOCUMENTED_MODULES,
    build_api_reference_markdown,
)
from daf_okn.core.project_paths import project_output_dirs, resolve_project_root  # noqa: E402

SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))
from generate_api_docs import run_api_doc_generation  # noqa: E402


def _public_package_modules() -> set[str]:
    """Every non-private daf_okn module except the entrypoint and _runtime."""
    package_root = Path(daf_okn.__file__).resolve().parent
    return {
        "daf_okn." + ".".join(path.relative_to(package_root).with_suffix("").parts)
        for path in package_root.rglob("*.py")
        if not path.stem.startswith("_") and path.stem != "__main__"
    }


def test_build_api_reference_markdown_contains_core_symbols() -> None:
    """The reference names real daf-okn symbols and no retired optimizer API."""
    text = build_api_reference_markdown()
    for symbol in (
        "GraphDocument",
        "OKNRegistry",
        "compute_metrics",
        "inspect_artifacts",
        "check_member",
    ):
        assert symbol in text
    assert "OptimizationResult" not in text


def test_api_reference_documents_every_public_package_module() -> None:
    """_DOCUMENTED_MODULES covers every non-private module that lives in the package."""
    documented = set(_DOCUMENTED_MODULES)
    assert _public_package_modules() <= documented
    assert len(documented) == len(_DOCUMENTED_MODULES)


def test_path_documentation_matches_project_paths(tmp_path: Path) -> None:
    """The path docs quote the real resolver signature and output-dir keys."""
    assert list(inspect.signature(resolve_project_root).parameters) == ["package_name"]

    conventions = (SCRIPTS_DIR / "CONVENTIONS.md").read_text(encoding="utf-8")
    assert 'resolve_project_root("daf_okn")' in conventions
    assert "resolve_project_root()" not in conventions

    expected = sorted(set(project_output_dirs(tmp_path)) - {"output"})
    bullet = re.compile(r"project_output_dirs\(project_root=None\)`[^`]*`output/\{([^}]+)\}`")
    for relative in ("AGENTS.md", "daf_okn/AGENTS.md"):
        text = (REPO_ROOT / "src" / relative).read_text(encoding="utf-8")
        match = bullet.search(text)
        assert match, relative
        assert sorted(match.group(1).split(",")) == expected


def test_run_api_doc_generation_writes_api_reference(tmp_path: Path) -> None:
    """Generation writes the introspected reference to the requested project root."""
    result = run_api_doc_generation(tmp_path / "proj")
    api_path = Path(result["api_reference"])
    assert api_path.exists()
    body = api_path.read_text(encoding="utf-8")
    assert body == build_api_reference_markdown()
