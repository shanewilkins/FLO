"""Verify documentation contracts without maintaining a second registry."""

import re
from pathlib import Path

from scripts.checks.check_docs_governance import ROOT, check, evidence_errors


def test_delivery_evidence_and_schema():
    assert not list(check(ROOT))


def test_unresolved_evidence(tmp_path):
    directory = tmp_path / ".roadmap/issues"
    directory.mkdir(parents=True)
    issue = directory / "example.md"
    issue.write_text("- Evidence `tests/example.py::test_missing`\n")
    assert len(list(evidence_errors(tmp_path))) == 1
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests/example.py").write_text("def test_missing(): pass\n")
    assert not list(evidence_errors(tmp_path))


def test_reader_index_covers_all_documents():
    docs = Path("docs")
    index = docs / "README.md"
    links = set(re.findall(r"\]\(([^)]+)\)", index.read_text()))
    for document in docs.rglob("*.md"):
        if document != index:
            assert str(document.relative_to(docs)) in links
