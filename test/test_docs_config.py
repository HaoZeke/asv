import pathlib
import re

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent


def test_docs_requirements_are_pinned():
    req = (ROOT / "docs" / "requirements.txt").read_text(encoding="utf-8")
    pkgs = [
        line.strip()
        for line in req.splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]
    assert pkgs, "docs/requirements.txt must list pinned packages"
    for line in pkgs:
        assert "==" in line, f"expected exact pin in docs/requirements.txt: {line}"
    names = {line.split("==")[0].lower() for line in pkgs}
    for required in ("sphinx", "furo", "sphinx-autoapi", "sphinxcontrib-bibtex"):
        assert required in names


def test_readthedocs_uses_locked_requirements():
    rtd = yaml.safe_load((ROOT / ".readthedocs.yaml").read_text(encoding="utf-8"))
    installs = rtd["python"]["install"]
    assert any(
        isinstance(entry, dict) and entry.get("requirements") == "docs/requirements.txt"
        for entry in installs
    )


def test_ci_docs_workflow_pins_actions_and_constraints():
    wf_text = (ROOT / ".github" / "workflows" / "ci_docs.yml").read_text(encoding="utf-8")
    wf = yaml.safe_load(wf_text)
    assert wf["permissions"] == {"contents": "read"}
    assert "-c docs/requirements.txt" in wf_text
    assert "sphinx-build" in wf_text
    uses = re.findall(r"uses:\s*([^\s#]+)", wf_text)
    assert uses, "ci_docs.yml must invoke GitHub Actions"
    for ref in uses:
        assert re.fullmatch(r"[^@]+@[0-9a-f]{40}", ref), f"unpinned action ref: {ref}"


def test_docs_discoverability_and_intersphinx():
    conf = (ROOT / "docs" / "source" / "conf.py").read_text(encoding="utf-8")
    assert '" https://' not in conf
    assert "html_baseurl" in conf
    robots = (ROOT / "docs" / "source" / "robots.txt").read_text(encoding="utf-8")
    assert "Content-Signal:" in robots
    llms = (ROOT / "docs" / "source" / "llms.txt").read_text(encoding="utf-8")
    assert "asv" in llms.lower()
