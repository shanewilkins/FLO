"""The render-intent validator must accept exactly the choices the renderer accepts."""

from typing import get_args

import pytest

from flo.errors import ValidationError
from flo.process.ir.models import IR
from flo.process.ir.validate_render_intent import validate_render_intent
from flo.render.options import (
    _OPTION_ALIASES,
    LayoutWrap,
    SpaghettiChannel,
    SpaghettiPeopleMode,
    SppmLabelDensity,
    SppmStepNumbering,
)


class TestAuthoredRenderChoicesMatchRuntime:
    """The validator's authored value sets must accept exactly what the renderer accepts."""

    CHOICE_FIELDS = (
        ("spaghetti", "channel", "spaghetti_channel", SpaghettiChannel),
        ("spaghetti", "people_mode", "spaghetti_people_mode", SpaghettiPeopleMode),
        ("layout", "wrap", "layout_wrap", LayoutWrap),
        ("sppm", "label_density", "sppm_label_density", SppmLabelDensity),
        ("sppm", "node_numbering", "sppm_step_numbering", SppmStepNumbering),
    )

    @staticmethod
    def _validate(section: str, key: str, value):
        if section == "layout":
            view = {"layout": {key: value}}
        else:
            view = {"diagram": section, section: {key: value}}
        validate_render_intent(
            IR(name="p", nodes=[], edges=[], render_intent={"defaults": view})
        )

    def test_every_runtime_value_and_alias_is_accepted(self):
        for section, key, flat, literal in self.CHOICE_FIELDS:
            accepted = set(get_args(literal)) | set(_OPTION_ALIASES.get(flat, {}))
            for value in accepted:
                self._validate(section, key, value)

    @pytest.mark.parametrize(
        ("section", "key", "value"),
        [
            ("spaghetti", "channel", "equipment"),
            ("spaghetti", "people_mode", "individual"),
            ("layout", "wrap", "manual"),
            ("layout", "wrap", "none"),
            ("sppm", "node_numbering", "visible"),
            ("sppm", "node_numbering", "hidden"),
            ("sppm", "node_numbering", "none"),
        ],
    )
    def test_values_the_runtime_would_silently_replace_are_rejected(
        self, section, key, value
    ):
        with pytest.raises(ValidationError):
            self._validate(section, key, value)

    def test_node_and_edge_numbering_together_are_rejected(self):
        with pytest.raises(ValidationError):
            validate_render_intent(
                IR(
                    name="p",
                    nodes=[],
                    edges=[],
                    render_intent={
                        "views": {
                            "v": {
                                "sppm": {
                                    "node_numbering": "node",
                                    "edge_numbering": "edge",
                                }
                            }
                        }
                    },
                )
            )
