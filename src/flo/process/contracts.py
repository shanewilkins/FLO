"""Pydantic boundary contracts for FLO-owned process semantics."""

from __future__ import annotations

import functools
import json
import math
from typing import Annotated, Any, Generic, Literal, TypeGuard, TypeVar

from pydantic import (
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Discriminator,
    Field,
    JsonValue,
    StringConstraints,
    Tag,
    TypeAdapter,
    ValidationError,
    field_validator,
    model_validator,
)

from .field_applicability import inapplicable_fields

NonBlank = Annotated[str, StringConstraints(pattern=r"\S")]
NonNegativeNumber = Annotated[int | float, Field(ge=0)]
PositiveInteger = Annotated[int, Field(gt=0)]
T = TypeVar("T")

MeasurementBasis = Literal["observed", "simulated", "estimated", "planned", "target"]
CoreMeasurementMethod = Literal[
    "count",
    "sum",
    "minimum",
    "maximum",
    "mean",
    "median",
    "mode",
    "percentile",
    "standard_deviation",
]
NamespacedMeasurementMethod = Annotated[
    str, StringConstraints(pattern=r"^[a-z][a-z0-9_.-]*:[a-z][a-z0-9_.-]*$")
]
ValueClass = Literal["VA", "RNVA", "NVA", "unknown"]
HandoffType = Literal[
    "responsibility",
    "information",
    "material",
    "system",
    "location",
    "mixed",
]


class ContractModel(BaseModel):
    """Strict FLO contract object with no implicit extension fields."""

    model_config = ConfigDict(strict=True, extra="forbid")


def _is_finite_number(value: object) -> TypeGuard[int | float]:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def _finite_numeric(value: Any) -> Any:
    """Reject numeric overflow before a Pydantic float-union conversion."""
    if isinstance(value, (int, float)) and not _is_finite_number(value):
        raise ValueError("numeric evidence must be finite")
    return value


def _json_extensions(value: Any) -> Any:
    """Require portable JSON annotations, including finite nested numbers."""
    try:
        json.dumps(value, allow_nan=False)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("extensions must contain finite JSON data") from exc
    return value


type Extensions = Annotated[dict[str, JsonValue], BeforeValidator(_json_extensions)]


class MeasurementResult(ContractModel):
    """One named statistical result within a measurement profile."""

    method: CoreMeasurementMethod | NamespacedMeasurementMethod
    value: NonNegativeNumber | NonBlank | list[JsonValue]
    unit: NonBlank
    parameters: dict[str, JsonValue] | None = None

    @field_validator("value", "parameters", mode="before")
    @classmethod
    def portable_evidence(cls, value: Any) -> Any:
        """Require finite JSON evidence even in unselected statistical results."""
        try:
            json.dumps(value, allow_nan=False)
        except (TypeError, ValueError, OverflowError, RecursionError) as exc:
            raise ValueError("must contain finite JSON data") from exc
        return value

    @model_validator(mode="after")
    def validate_value(self) -> MeasurementResult:
        """Reject non-finite numeric evidence and incomplete percentiles."""
        if isinstance(self.value, (int, float)) and not _is_finite_number(self.value):
            raise ValueError("value must be finite and nonnegative")
        if self.method == "percentile":
            percentile = (self.parameters or {}).get("percentile")
            if not _is_finite_number(percentile) or not 0 <= percentile <= 100:
                raise ValueError(
                    "percentile results require parameters.percentile between 0 and 100"
                )
        return self


class MeasurementProfile(ContractModel):
    """A supplied measurement profile with explicit evidence and selectors."""

    basis: MeasurementBasis
    results: Annotated[dict[NonBlank, MeasurementResult], Field(min_length=1)]
    primary: NonBlank
    analysis_input: NonBlank | None = None
    observation_count: PositiveInteger | None = None
    observation_unit: NonBlank | None = None
    cohort: NonBlank | None = None
    aggregation_level: NonBlank | None = None
    observation_window: NonBlank | None = None
    evidence_ref: NonBlank | None = None
    extensions: Extensions | None = None

    @model_validator(mode="after")
    def validate_selectors(self) -> MeasurementProfile:
        """Require presentation and analysis selectors to resolve by name."""
        if self.primary not in self.results:
            raise ValueError("primary must reference a named result")
        if self.analysis_input is not None and self.analysis_input not in self.results:
            raise ValueError("analysis_input must reference a named result")
        if (self.observation_count is None) != (self.observation_unit is None):
            raise ValueError(
                "observation_count and observation_unit must be supplied together"
            )
        return self


class MeasurementReference(ContractModel):
    """A reference to a measurement owned by another process step."""

    ref: Annotated[str, StringConstraints(pattern=r"^[\s\S]*\S[\s\S]*\.[a-z_]+$")]


def _measurement_kind(value: Any) -> str:
    """Select reference diagnostics by the authored ref key, including invalid refs."""
    if isinstance(value, MeasurementReference) or (
        isinstance(value, dict) and "ref" in value
    ):
        return "MeasurementReference"
    return "MeasurementProfile"


type Measurement = Annotated[
    Annotated[MeasurementProfile, Tag("MeasurementProfile")]
    | Annotated[MeasurementReference, Tag("MeasurementReference")],
    Discriminator(_measurement_kind),
]
MEASUREMENT_ADAPTER = TypeAdapter(Measurement)


class HandoffRelation(ContractModel):
    """An explicit transfer of responsibility, information, or custody."""

    type: HandoffType | None = None
    extensions: Extensions | None = None


class ReworkFrequency(ContractModel):
    """Observed rework frequency with an explicit denominator."""

    basis: MeasurementBasis
    numerator: NonNegativeNumber
    denominator: PositiveInteger
    observation_unit: NonBlank
    evidence_ref: NonBlank | None = None

    @model_validator(mode="before")
    @classmethod
    def finite_counts(cls, value: Any) -> Any:
        """Reject overflow before Pydantic attempts numeric union conversion."""
        if isinstance(value, dict):
            for key in ("numerator", "denominator"):
                count = value.get(key)
                if isinstance(count, (int, float)) and not _is_finite_number(count):
                    raise ValueError("frequency counts must be finite numbers")
        return value

    @model_validator(mode="after")
    def validate_fraction(self) -> ReworkFrequency:
        """Require the affected count not to exceed its population."""
        if not _is_finite_number(self.numerator) or not _is_finite_number(
            self.denominator
        ):
            raise ValueError("frequency counts must be finite")
        if self.numerator > self.denominator:
            raise ValueError("numerator must not exceed denominator")
        return self


class ReworkRelation(ContractModel):
    """An explicit correction or repetition relationship."""

    reason: NonBlank | None = None
    frequency: ReworkFrequency | None = None
    note: NonBlank | None = None
    extensions: Extensions | None = None


class BranchConfig(ContractModel):
    """Authored branch selection mechanism and optional resource eligibility."""

    mode: Literal["dispatch", "probabilistic", "external", "unspecified"]
    policy: NonBlank | None = None
    eligible_resources: Annotated[list[NonBlank], Field(min_length=1)] | None = None

    @field_validator("eligible_resources")
    @classmethod
    def unique_resources(cls, value: list[str] | None) -> list[str] | None:
        """Eligibility names each resource at most once."""
        if value is not None and len(set(value)) != len(value):
            raise ValueError("must contain unique resource IDs")
        return value


class CanonicalNodeContract(ContractModel):
    """Generated-schema boundary for one flattened canonical node."""

    id: NonBlank
    kind: Literal[
        "start",
        "task",
        "system_task",
        "queue",
        "wait",
        "decision",
        "branch",
        "end",
        "subprocess",
        "parallel_split",
        "parallel_join",
    ]
    name: NonBlank | None = None
    description: NonBlank | None = None
    lane: NonBlank | None = None
    location: NonBlank | None = None
    subprocess_parent: NonBlank | None = None
    branch: BranchConfig | None = None
    consumes: list[NonBlank] = Field(default_factory=list)
    produces: list[NonBlank] = Field(default_factory=list)
    performed_by: list[NonBlank] = Field(default_factory=list)
    uses: list[NonBlank] = Field(default_factory=list)
    value_class: ValueClass | None = None
    cycle_time: MeasurementProfile | None = None
    wait_time: Measurement | None = None
    changeover_time: MeasurementProfile | None = None
    extensions: Extensions | None = None

    @model_validator(mode="after")
    def validate_applicability(self) -> CanonicalNodeContract:
        """Apply the same semantic field matrix to canonical exchange input."""
        forbidden = inapplicable_fields(self.kind, set(self.model_fields_set))
        if forbidden:
            raise ValueError(
                f"{', '.join(sorted(forbidden))} cannot be declared on kind '{self.kind}'"
            )
        return self


class CanonicalEdgeContract(ContractModel):
    """Generated-schema boundary for one canonical transition."""

    source: NonBlank
    target: NonBlank
    id: NonBlank | None = None
    outcome: NonBlank | None = None
    route: NonBlank | None = None
    label: NonBlank | None = None
    handoff: HandoffRelation | None = None
    rework: ReworkRelation | None = None
    extensions: Extensions | None = None


class CanonicalNamedIdentityContract(ContractModel):
    """Strict named process context without a lane classification."""

    id: NonBlank
    name: NonBlank
    extensions: Extensions | None = None


class CanonicalIdentityContract(CanonicalNamedIdentityContract):
    """Named responsibility lane with optional role, team or system type."""

    type: Literal["role", "team", "system"] | None = None


class CountQuantity(ContractModel):
    """An integral count of indivisible entities."""

    kind: Literal["count"]
    value: PositiveInteger
    unit: Literal["each"] | None = None
    qualifier: str | None = None


class MeasureQuantity(ContractModel):
    """A measured amount; dimensional equivalence remains domain-owned."""

    kind: Literal["measure"]
    value: Annotated[
        int | float, Field(gt=0, allow_inf_nan=False), BeforeValidator(_finite_numeric)
    ]
    unit: NonBlank
    canonical_value: (
        Annotated[
            int | float,
            Field(gt=0, allow_inf_nan=False),
            BeforeValidator(_finite_numeric),
        ]
        | None
    ) = None
    canonical_unit: NonBlank | None = None

    @model_validator(mode="after")
    def validate_canonical_pair(self) -> MeasureQuantity:
        """Require canonical amount and unit to be supplied together."""
        if (self.canonical_value is None) != (self.canonical_unit is None):
            raise ValueError(
                "canonical_value and canonical_unit must be provided together"
            )
        return self


type Quantity = Annotated[CountQuantity | MeasureQuantity, Field(discriminator="kind")]


class EntityContract(ContractModel):
    """Common identity and optional supplied amount for declared entities."""

    id: NonBlank
    name: NonBlank
    quantity: Quantity | None = None
    extensions: Extensions | None = None


class ItemContract(EntityContract):
    """A material or information object flowing through work."""

    kind: Literal["material", "information"]


class ResourceContract(EntityContract):
    """A person or equipment resource used by work."""

    kind: Literal["person", "equipment"]


class SpatialContract(ContractModel):
    """Coordinates whose physical unit compatibility is domain-owned."""

    x: Annotated[
        int | float, Field(allow_inf_nan=False), BeforeValidator(_finite_numeric)
    ]
    y: Annotated[
        int | float, Field(allow_inf_nan=False), BeforeValidator(_finite_numeric)
    ]
    unit: NonBlank | None = None


class LocationContract(EntityContract):
    """A named operational place with optional spatial evidence."""

    kind: NonBlank | None = None
    spatial: SpatialContract | None = None


# Generic[T] instead of PEP 695 syntax: pydantic 2.12 cannot resolve the PEP 695 form.
class EntityGroup(BaseModel, Generic[T]):  # noqa: UP046
    """A labeled group containing nested groups or entity lists."""

    model_config = ConfigDict(strict=True, extra="allow")
    # Pydantic's documented typed-extra hook narrows BaseModel's writable Any slot.
    __pydantic_extra__: dict[str, list[T] | EntityGroup[T]] = Field(init=False)  # ty: ignore[incompatible-mutable-override]
    name: NonBlank | None = None

    @model_validator(mode="after")
    def validate_children(self) -> EntityGroup[T]:
        """Require actual collections and nonblank group keys."""
        if not self.__pydantic_extra__ or any(
            not key.strip() for key in self.__pydantic_extra__
        ):
            raise ValueError(
                "groups require at least one collection with a nonblank key"
            )
        return self

    @model_validator(mode="after")
    def validate_entries(self) -> EntityGroup[T]:
        """Enforce the parametrized entry type on every collection in this group.

        Pydantic 2.12 does not substitute ``T`` into the typed extras annotation, so
        the check runs here per parametrization. Nested groups are validated by their
        own parametrized validator.
        """
        args = type(self).__pydantic_generic_metadata__["args"]
        if not args or not self.__pydantic_extra__:
            return self
        item = args[0]
        # Pydantic 2.12 can surface its own ``__pydantic_extra__`` slot as an extra key.
        for key, value in list(self.__pydantic_extra__.items()):
            if key.startswith("__") or isinstance(value, type(self)):
                continue
            try:
                if isinstance(value, list):
                    self.__pydantic_extra__[key] = _entry_list_adapter(
                        item
                    ).validate_python(value)
                else:
                    self.__pydantic_extra__[key] = type(self).model_validate(value)
            except ValidationError as error:
                raise ValidationError.from_exception_data(
                    title=type(self).__name__,
                    line_errors=[
                        {
                            "type": line["type"],
                            "loc": (key, *line["loc"]),
                            "input": line["input"],
                            "ctx": line.get("ctx", {}),
                        }
                        for line in error.errors()
                    ],
                ) from None
        return self


type EntityCollection[T] = list[T] | EntityGroup[T]


@functools.cache
def _entry_list_adapter(item: Any) -> TypeAdapter[list[Any]]:
    """Validate a group's entry list as ``list[item]``, cached per parametrization."""
    return TypeAdapter(list[item])


class CanonicalProcessContract(ContractModel):
    """Canonical process identity and typed process-level evidence."""

    id: NonBlank
    name: NonBlank
    version: int | str | None = None
    owner: CanonicalNamedIdentityContract | None = None
    business_units: list[CanonicalNamedIdentityContract] | None = None
    lead_time: MeasurementProfile | None = None
    items: EntityCollection[ItemContract] | None = None
    resources: EntityCollection[ResourceContract] | None = None
    locations: EntityCollection[LocationContract] | None = None
    render: dict[str, Any] | None = None
    extensions: Extensions | None = None


class CanonicalIRContract(ContractModel):
    """Generated canonical exchange contract."""

    process: CanonicalProcessContract
    nodes: Annotated[list[CanonicalNodeContract], Field(min_length=1)]
    edges: list[CanonicalEdgeContract]
    lanes: list[CanonicalIdentityContract] | None = None


__all__ = [
    "MEASUREMENT_ADAPTER",
    "CanonicalEdgeContract",
    "CanonicalIRContract",
    "CanonicalIdentityContract",
    "CanonicalNamedIdentityContract",
    "CanonicalNodeContract",
    "CanonicalProcessContract",
    "ContractModel",
    "HandoffRelation",
    "HandoffType",
    "Measurement",
    "MeasurementBasis",
    "MeasurementProfile",
    "MeasurementReference",
    "MeasurementResult",
    "NonBlank",
    "ReworkFrequency",
    "ReworkRelation",
    "ValueClass",
]
