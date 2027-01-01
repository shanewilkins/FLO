"""Build a self-contained browser probe from the local Wasm build and corpus."""

import base64
import json
from pathlib import Path

root = Path(__file__).resolve().parents[2]
folder = root / "tests/fixtures/compiler/s1"
cases = json.loads((folder / "expected.json").read_text())
streams = {name: (folder / name).read_text() for name in cases}
wasm = root / "target/wasm32-unknown-unknown/release/flo_compiler.wasm"
template = """<!doctype html><title>S1 browser probe</title><pre>Starting</pre><script>
const bytes = Uint8Array.from(atob("WASM_BYTES"), c => c.charCodeAt(0));
const sources = SOURCES;
const expected = EXPECTED;
const {exports: api} = new WebAssembly.Instance(new WebAssembly.Module(bytes));
const results = [];
for (const [file, source] of Object.entries(sources)) {
    const input = new TextEncoder().encode(source);
    const ptr = api.input();
    new Uint8Array(api.memory.buffer, ptr, input.length).set(input);
    const n = api.run(input.length);
    const out = new Uint8Array(api.memory.buffer, api.output(), n);
    const value = JSON.parse(new TextDecoder().decode(out));
    if (JSON.stringify(value) !== JSON.stringify(expected[file])) {
        throw new Error(file + " " + JSON.stringify(value));
    }
    results.push(file);
}
document.querySelector("pre").textContent = results.length + " passed";
</script>"""
html = template.replace("WASM_BYTES", base64.b64encode(wasm.read_bytes()).decode())
html = html.replace("SOURCES", json.dumps(streams).replace("<", "\\u003c"))
html = html.replace(
    "EXPECTED", json.dumps(cases, sort_keys=True).replace("<", "\\u003c")
)
(root / "target/s1.html").write_text(html)
