"""Published review artifacts share the ordinary CLI and export paths."""

import json
from hashlib import sha256
from zipfile import ZipFile

from click.testing import CliRunner

from flo.app.cli import cli

SOURCE = """\
spec_version: '0.1'
process:
  id: review
  name: Review <example>
  version: '1.1'
  render:
    views:
      overview: {diagram: sppm}
      responsibility: {diagram: swimlane}
steps:
- id: begin
  kind: start
- id: waiting
  kind: queue
  wait_time: {ref: check.wait_time}
- id: check
  kind: task
  wait_time:
    basis: observed
    primary: median
    observation_count: 3
    observation_unit: referral
    evidence_ref: 'book:timings?<ref>'
    results:
      median: {method: median, value: 0, unit: min}
      p90:
        method: percentile
        value: 5
        unit: min
        parameters: {percentile: 90}
  changeover_time:
    basis: estimated
    primary: mean
    results:
      mean: {method: mean, value: 2, unit: min}
- id: finish
  kind: end
"""


def test_bundle_reproduces_standalone_views_and_hashes(tmp_path):
    model = tmp_path / "review.flo"
    model.write_text(SOURCE, encoding="utf-8")
    another_checkout = tmp_path / "second"
    another_checkout.mkdir()
    another_model = another_checkout / model.name
    another_model.write_text(SOURCE, encoding="utf-8")
    first = tmp_path / "first.zip"
    second = tmp_path / "second.zip"
    runner = CliRunner()

    result = runner.invoke(cli, ["bundle", str(model), "-o", str(first)])
    assert result.exit_code == 0, result.output
    result = runner.invoke(
        cli,
        [
            "bundle",
            str(another_model),
            "--view",
            "overview",
            "--view",
            "responsibility",
            "-o",
            str(second),
        ],
    )
    assert result.exit_code == 0, result.output
    assert first.read_bytes() == second.read_bytes()

    with ZipFile(first) as archive:
        manifest = json.loads(archive.read("manifest.json"))
        assert manifest["model"]["version"] == "1.1"
        assert manifest["source"]["entry"] == "review.flo"
        assert manifest["source"]["sha256"] == sha256(SOURCE.encode()).hexdigest()
        assert manifest["flo_version"]
        assert set(manifest["artifact_sha256"]) == set(archive.namelist()) - {
            "manifest.json"
        }
        for name, digest in manifest["artifact_sha256"].items():
            assert sha256(archive.read(name)).hexdigest() == digest
        assert [view["name"] for view in manifest["views"]] == [
            "overview",
            "responsibility",
        ]
        assert manifest["diagnostics"]["warning_count"] > 0
        for view, diagram in zip(manifest["views"], ("sppm", "swimlane"), strict=True):
            direct = runner.invoke(cli, ["render", str(model), "--view", view["name"]])
            assert direct.exit_code == 0, direct.output
            assert f'data-flo-diagram="{diagram}"' in direct.stdout
            assert (
                archive.read(view["path"]).decode().rstrip() == direct.stdout.rstrip()
            )


def test_bundle_rejects_unknown_views_and_existing_destination(tmp_path):
    runner = CliRunner()
    destination = tmp_path / "review.zip"
    command = ["bundle", "-", "-o", str(destination)]

    result = runner.invoke(cli, [*command, "--view", "absent"], input=SOURCE)
    assert result.exit_code != 0
    assert "Unknown bundle view 'absent'" in result.stderr
    assert not destination.exists()

    destination.write_bytes(b"existing")
    result = runner.invoke(cli, command, input=SOURCE)
    assert result.exit_code != 0
    assert destination.read_bytes() == b"existing"


def test_bundle_leaves_no_archive_when_a_selected_view_cannot_render(tmp_path):
    destination = tmp_path / "review.zip"
    source = SOURCE.replace(
        "responsibility: {diagram: swimlane}",
        "responsibility: {diagram: sppm, layout: {width: 1px, height: 1px}}",
    )
    result = CliRunner().invoke(
        cli, ["bundle", "-", "-o", str(destination)], input=source
    )

    assert result.exit_code == 5, result.output
    assert not destination.exists()


def test_bundle_uses_default_view_when_none_are_declared(tmp_path):
    destination = tmp_path / "review.zip"
    source = SOURCE.replace(
        "views:\n      overview: {diagram: sppm}\n      responsibility: {diagram: swimlane}",
        "views: null",
    )
    result = CliRunner().invoke(
        cli, ["bundle", "-", "-o", str(destination)], input=source
    )

    assert result.exit_code == 0, result.output
    with ZipFile(destination) as archive:
        manifest = json.loads(archive.read("manifest.json"))
        (view,) = manifest["views"]
        assert view["name"] == "default"
        assert b'data-flo-diagram="sppm"' in archive.read(view["path"])


def test_measurement_export_keeps_unselected_results_zero_and_references():
    result = CliRunner().invoke(
        cli, ["export", "-", "--export", "measurements"], input=SOURCE
    )

    assert result.exit_code == 0, result.output
    report = result.stdout
    assert "Review &lt;example&gt;" in report
    assert "book:timings?&lt;ref&gt;" in report
    assert "<td>median</td><td>median</td><td>0</td><td>min</td>" in report
    assert "<td>p90</td><td>percentile</td><td>5</td>" in report
    assert "{&quot;percentile&quot;: 90}" in report
    assert "<dt>Observation count</dt><dd>3</dd>" in report
    assert "<dt>Basis</dt><dd>estimated</dd>" in report
    assert "<td>lead_time</td><td>Unknown</td>" in report
    assert "<td>wait_time</td><td>Uses check.wait_time</td>" in report
