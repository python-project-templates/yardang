import importlib.metadata
import runpy
from pathlib import Path

import pytest

from yardang.build import generate_docs_configuration


@pytest.mark.parametrize(
    ("mermaid_version", "expected", "removed"),
    [
        ("2.1.1", {"mermaid_d3_zoom", "mermaid_include_elk", "mermaid_include_zenuml"}, {"mermaid_zoom"}),
        ("3.0.0a4", {"mermaid_zoom"}, {"mermaid_d3_zoom", "mermaid_include_elk", "mermaid_include_zenuml"}),
    ],
)
def test_mermaid_options_match_installed_version(tmp_path, monkeypatch, mermaid_version, expected, removed):
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname = "test-project"\nversion = "1.0.0"\n\n[tool.yardang]\nroot = "README.md"\nuse-autoapi = false\n'
    )
    (tmp_path / "README.md").write_text("# Test Project\n")
    monkeypatch.chdir(tmp_path)

    real_version = importlib.metadata.version
    monkeypatch.setattr(importlib.metadata, "version", lambda name: mermaid_version if name == "sphinxcontrib-mermaid" else real_version(name))

    with generate_docs_configuration() as conf_dir:
        namespace = runpy.run_path(str(Path(conf_dir) / "conf.py"))

    assert namespace["mermaid_fullscreen"] is True
    assert all(namespace[name] is True for name in expected)
    assert not removed & namespace.keys()
