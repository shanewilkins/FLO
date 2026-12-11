"""Minimal marimo WASM example using FLO's public browser renderer."""

import marimo

app = marimo.App()


@app.cell
def _():
    import marimo as mo
    from js import location

    from flo import validate
    from flo.render import BrowserElkLayout, render_artifact_async

    assets = "/flo-assets/flo-0.5.1-elk-0.12.1"
    layout = BrowserElkLayout(f"{location.origin}{assets}/elk-worker.min.js")
    return layout, mo, render_artifact_async, validate


@app.cell
def _(mo):
    source = mo.ui.text_area(
        label="FLO model",
        value="""spec_version: "0.1"
process:
  id: intake
  name: Intake
steps:
  - id: start
    kind: start
  - id: review
    kind: task
    name: Review intake
  - id: finish
    kind: end
""",
        rows=14,
        full_width=True,
    )
    source  # noqa: B018 - marimo displays the cell's last expression.
    return (source,)


@app.cell
async def _(layout, mo, render_artifact_async, source, validate):
    from html import escape

    model = validate(source.value)
    if model.value is None or not model.ok:
        messages = "\n".join(item.message for item in model.diagnostics)
        output = mo.Html(f"<pre>{escape(messages)}</pre>")
    else:
        diagram = await render_artifact_async(
            model.value, {"diagram": "sppm"}, layout_engine=layout
        )
        output = mo.Html(diagram.content)
    output  # noqa: B018 - marimo displays the cell's last expression.
    return


if __name__ == "__main__":
    app.run()
