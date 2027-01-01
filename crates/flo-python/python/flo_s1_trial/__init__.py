"""Private feasibility trial, separate from the released flo namespace."""

import json

from ._flo_s1 import compile, compile_revision

__all__ = ["compile", "compile_revision", "observe"]


def observe(source: str, file: str) -> dict:
    """Return the small fixture projection from the native result."""
    return json.loads(compile(source, file).observation())
