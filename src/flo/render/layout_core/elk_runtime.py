"""Run the bundled ELK engine in a bounded QuickJS-NG subprocess."""

from __future__ import annotations

import json
import subprocess
import sys
from importlib.util import find_spec
from pathlib import Path
from typing import Any

from .elk_errors import (
    ElkEngineProtocolError,
    ElkEngineSubprocessError,
    ElkEngineTimeoutError,
    ElkRuntimeUnavailableError,
)

_DEFAULT_TIMEOUT_SECONDS = 10.0
_QUICKJS_SCRIPT = Path(__file__).with_name("elk_quickjs.py")


def run_elkjs_layout(
    payload: dict[str, Any],
    *,
    timeout_seconds: float = _DEFAULT_TIMEOUT_SECONDS,
) -> dict[str, Any]:
    """Execute ELK in QuickJS-NG and enforce a wall-clock timeout."""
    command = _layout_command()

    try:
        result = subprocess.run(  # noqa: S603 - Trusted executable and fixed script, no shell.
            command,
            input=json.dumps(payload),
            text=True,
            capture_output=True,
            timeout=timeout_seconds,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise ElkEngineTimeoutError(
            f"ELK runtime timed out after {timeout_seconds:g}s."
        ) from exc
    except OSError as exc:
        raise ElkRuntimeUnavailableError(
            f"Failed to invoke QuickJS-NG runtime '{command[0]}': {exc}"
        ) from exc

    if result.returncode != 0:
        stderr = result.stderr.strip()
        raise ElkEngineSubprocessError(
            f"ELK runtime exited with code {result.returncode}"
            + (f": {stderr}" if stderr else "")
        )

    try:
        response = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        stderr = result.stderr.strip()
        detail = f" {stderr}" if stderr else ""
        raise ElkEngineProtocolError(
            f"ELK runtime returned invalid JSON.{detail}"
        ) from exc

    if not isinstance(response, dict):
        raise ElkEngineProtocolError("ELK runtime returned a non-object JSON payload.")
    return response


def _layout_command() -> list[str]:
    if find_spec("quickjs") is None:
        raise ElkRuntimeUnavailableError(
            "QuickJS-NG is unavailable. Reinstall flo-lang with its dependencies."
        )
    if not _QUICKJS_SCRIPT.exists():
        raise ElkRuntimeUnavailableError(
            f"ELK runtime script not found at '{_QUICKJS_SCRIPT}'."
        )
    return [sys.executable, "-P", str(_QUICKJS_SCRIPT)]
