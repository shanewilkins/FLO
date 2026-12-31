"""Check design examples independently of the released FLO dialect."""

import json
import re
from pathlib import Path

import pytest
import yaml

DESIGN = Path("docs")
CASES = Path("tests/fixtures/compiler/s1")
EXPECTED = json.loads((CASES / "expected.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize(
    "path",
    [
        DESIGN / "white_paper.md",
        DESIGN / "language_specification.md",
        DESIGN / "research/workflow_patterns.md",
    ],
)
def test_candidate_snippets_are_yaml_streams(path):
    source = path.read_text(encoding="utf-8")
    snippets = re.findall(r"^([`~]{3})yaml\n(.*?)^\1$", source, re.M | re.S)
    assert snippets
    for _, snippet in snippets:
        documents = list(yaml.safe_load_all(snippet))
        assert documents and all(isinstance(doc, (dict, list)) for doc in documents)


def test_case_inventory():
    assert set(EXPECTED) == {path.name for path in CASES.glob("*.flo")}
    index = (CASES / "README.md").read_text(encoding="utf-8")
    assert all(f"]({name})" in index for name in EXPECTED)


@pytest.mark.parametrize("filename", EXPECTED)
def test_expected_locations_and_paths(filename):
    """Check fixture integrity only. A candidate compiler must still run these cases."""
    source = (CASES / filename).read_text(encoding="utf-8")
    expected = EXPECTED[filename]
    # Compose nodes before dictionary construction so duplicate keys remain visible.
    nodes = list(yaml.compose_all(source, Loader=yaml.SafeLoader))

    def position(node):
        return (node.start_mark.line + 1, node.start_mark.column + 1)

    def walk(node):
        yield node
        if isinstance(node, yaml.MappingNode):
            for key, value in node.value:
                yield from walk(key)
                yield from walk(value)
        elif isinstance(node, yaml.SequenceNode):
            for item in node.value:
                yield from walk(item)

    if "error" in expected:
        positions = {position(item) for node in nodes for item in walk(node)}
        assert tuple(expected["at"]) in positions
        for related in expected.get("related", []):
            assert tuple(related) in positions
        return

    documents = list(yaml.safe_load_all(source))
    assert [doc["process"] for doc in documents] == expected["definitions"]
    assert documents[0]["process"] == expected["root"]
    definitions = {doc["process"]: doc for doc in documents}
    locations = {
        position(value): (key.value, value.value)
        for node in nodes
        for item in walk(node)
        if isinstance(item, yaml.MappingNode)
        for key, value in item.value
        if key.value in {"ref", "process"}
    }
    for ref in expected["references"]:
        assert locations[tuple(ref["use"])] == ("ref", ref["target"])
        assert locations[tuple(ref["declaration"])] == ("process", ref["target"])

    def leaf_paths(body, path):
        if "steps" not in body:
            yield path
        for step in body.get("steps", []):
            if "ref" in step:
                target = step["ref"]
                yield from leaf_paths(
                    definitions[target], f"{path}/{step.get('id', target)}"
                )
            else:
                yield from leaf_paths(step, f"{path}/{step['process']}")

    assert list(leaf_paths(documents[0], expected["root"])) == expected["atoms"]
