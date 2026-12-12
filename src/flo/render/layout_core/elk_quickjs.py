"""Child process for local ELK layout with QuickJS-NG."""

from __future__ import annotations

import sys
from importlib import import_module
from pathlib import Path

# The bundled ELK API uses a timer queue to emulate its worker. QuickJS provides
# the JS language and promises, so the host supplies that queue.
_HOST = """
var global = globalThis;
const timers = [];
const console = {
    // The bundled ELK constructor attaches console.err as a promise catch handler,
    // so it must rethrow to keep registration failures visible.
    err(error) { throw error; },
    log() {},
    warn() {},
    error() {},
    group() {},
    groupCollapsed() {},
    groupEnd() {},
};
function setTimeout(callback, _delay, ...args) {
    timers.push(() => callback(...args));
}
function runNextTimer() {
    if (timers.length === 0) return false;
    timers.shift()();
    return true;
}
let result;
let failure;
function startLayout(input) {
    new ELK().layout(JSON.parse(input)).then(
        value => { result = JSON.stringify(value); },
        error => { failure = error; },
    );
}
function finishLayout() {
    if (failure) throw failure;
    if (result === undefined) throw new Error("ELK returned no layout.");
    return result;
}
"""


def main() -> int:
    """Read one JSON request on stdin and write one JSON response on stdout."""
    quickjs = import_module("quickjs")
    bundle = Path(__file__).with_name("vendor") / "elk.bundled.js"
    try:
        context = quickjs.Context()
        context.eval(_HOST)
        context.eval(bundle.read_text(encoding="utf-8"))
        context.get("startLayout")(sys.stdin.read())
        next_timer = context.get("runNextTimer")
        while context.execute_pending_job() or next_timer():
            pass
        sys.stdout.write(context.get("finishLayout")())
    except (quickjs.JSException, OSError) as exc:
        print(exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
