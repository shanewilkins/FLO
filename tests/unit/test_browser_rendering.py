"""Regression coverage for the async renderer and browser worker lifecycle."""

import asyncio
import json
from pathlib import Path
from types import SimpleNamespace
from xml.etree import ElementTree

import pytest

from flo import validate
from flo.render import render_artifact, render_artifact_async
from flo.render.browser import BrowserElkLayout
from flo.render.layout_core.elk_errors import (
    ElkEngineError,
    ElkEngineProtocolError,
    ElkEngineTimeoutError,
    ElkRuntimeUnavailableError,
)
from flo.render.layout_core.elk_runtime import run_elkjs_layout

REFERENCE = Path(__file__).resolve().parents[2] / "examples" / "reference"


@pytest.mark.parametrize(
    ("diagram", "name"),
    [("sppm", "sppm_feature_showcase.flo"), ("swimlane", "swimlane.flo")],
)
def test_async_svg_preserves_native_rendering_and_escapes_labels(diagram, name):
    source = (REFERENCE / name).read_text()
    label = 'Review <item> & "details"'
    source = source.replace("  name: ", f"  name: '{label}' # ", 1)
    model = validate(source)
    assert model.ok, model.report
    options = {"diagram": diagram, "layout_width": "8in", "layout_overflow": "scale"}

    async def engine(payload):
        return run_elkjs_layout(payload)

    artifact = asyncio.run(
        render_artifact_async(model.value, options, layout_engine=engine)
    )
    assert artifact == render_artifact(model.value, options)
    svg = ElementTree.fromstring(artifact.content)  # noqa: S314 - FLO-generated fixture.
    assert label in "".join(svg.itertext())
    assert svg.find(".//{*}item") is None


class Worker:
    def __init__(self, behavior):
        self.behavior = behavior
        self.commands = []
        self.closed = False

    def postMessage(self, request):
        command = request["cmd"]
        self.commands.append(command)
        if command == "register":
            self.onmessage(SimpleNamespace(data=SimpleNamespace(id=request["id"])))
            return
        match self.behavior:
            case "hang":
                return
            case "fail":
                self.onerror(SimpleNamespace(message="Worker load failed"))
            case "bad-reply":
                self.onmessage(SimpleNamespace(data=SimpleNamespace(id=-1)))
            case _:
                self.onmessage(
                    SimpleNamespace(
                        data=SimpleNamespace(id=request["id"], data=request["graph"])
                    )
                )

    def terminate(self):
        self.closed = True


@pytest.mark.parametrize(
    ("behavior", "error"),
    [
        ("hang", ElkEngineTimeoutError),
        ("fail", ElkEngineError),
        ("bad-reply", ElkEngineProtocolError),
        ("blocked", ElkRuntimeUnavailableError),
    ],
)
def test_browser_layout_recovers_and_reuses_a_worker(monkeypatch, behavior, error):
    workers = []
    behaviors = iter([behavior, "ok"])

    def new_worker(_url):
        next_behavior = next(behaviors)
        if next_behavior == "blocked":
            raise RuntimeError("Content Security Policy blocked the worker")
        worker = Worker(next_behavior)
        workers.append(worker)
        return worker

    modules = {
        "js": SimpleNamespace(
            JSON=SimpleNamespace(parse=json.loads, stringify=json.dumps),
            Object=SimpleNamespace(hasOwn=hasattr),
            Worker=SimpleNamespace(new=new_worker),
        ),
        "pyodide.ffi": SimpleNamespace(
            create_proxy=lambda callback: SimpleNamespaceProxy(callback)
        ),
    }
    monkeypatch.setattr("flo.render.browser.import_module", modules.__getitem__)

    async def run():
        layout = BrowserElkLayout("/worker.js", timeout_seconds=0.01)
        with pytest.raises(error):
            await layout({"id": "first"})
        assert all(worker.closed for worker in workers)
        assert await asyncio.gather(layout({"id": "a"}), layout({"id": "b"})) == [
            {"id": "a"},
            {"id": "b"},
        ]
        assert workers[-1].commands == ["register", "layout", "layout"]
        await layout.aclose()
        assert workers[-1].closed

    asyncio.run(run())


class SimpleNamespaceProxy:
    def __init__(self, callback):
        self.callback = callback

    def __call__(self, event):
        self.callback(event)

    def destroy(self):
        pass
