"""Enum-like constants for IR (moved under compiler.ir)."""

from enum import Enum


class NodeKind(Enum):
    """Kinds of nodes present in the canonical IR (mirrors ``CanonicalNodeContract.kind``)."""

    START = "start"
    TASK = "task"
    SYSTEM_TASK = "system_task"
    QUEUE = "queue"
    WAIT = "wait"
    DECISION = "decision"
    BRANCH = "branch"
    END = "end"
    SUBPROCESS = "subprocess"
    PARALLEL_SPLIT = "parallel_split"
    PARALLEL_JOIN = "parallel_join"


class LaneType(Enum):
    """Types of lanes used to group nodes."""

    SWIMLANE = "swimlane"
    GROUP = "group"


class ValueClass(Enum):
    """Semantic classes for typed values in node attributes."""

    STRING = "string"
    NUMBER = "number"


class ProcessValueClass(Enum):
    """Lean value classification for process steps."""

    VA = "VA"
    RNVA = "RNVA"
    NVA = "NVA"
    UNKNOWN = "unknown"


VALUE_CLASS_NODE_KINDS = frozenset({"task", "system_task", "subprocess"})


__all__ = [
    "VALUE_CLASS_NODE_KINDS",
    "LaneType",
    "NodeKind",
    "ProcessValueClass",
    "ValueClass",
]
