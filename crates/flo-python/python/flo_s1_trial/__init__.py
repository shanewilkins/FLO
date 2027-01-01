"""Private feasibility trial, separate from the released flo namespace."""

import json

from ._flo_s1 import compile, compile_revision, migrate_json, restore_json

__all__ = ["compile", "compile_revision", "migrate_json", "observe", "restore_json"]


def observe(source: str, file: str) -> dict:
    """Return the small fixture projection from the native result."""
    return json.loads(compile(source, file).observation())
