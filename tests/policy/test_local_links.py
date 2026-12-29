from pathlib import Path

from scripts.checks.check_links import missing_links


def test_relative_links_images_and_evidence():
    doc = Path("docs/design/topic/readme.md")
    content = """[Overview](../README.md#intro)
![Diagram](<two words.svg>)
[Report](report.json)
`docs/design/topic/evidence.json`
"""
    available = {doc.parent / "two words.svg", Path("docs/design/README.md")}
    assert list(missing_links(doc, content, available)) == [
        f"{doc}:3: missing local target report.json",
        f"{doc}:4: missing design artifact docs/design/topic/evidence.json",
    ]


def test_external_links_fragments_and_historical_paths():
    content = "[Web](https://example.org) [Section](#local) `docs/design/previous.md`"
    assert not list(missing_links(Path("docs/design/history/old.md"), content, set()))
