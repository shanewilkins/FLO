"""FLO consumes presentation values from the installed MPI producer."""

from importlib.metadata import version

from mpi_theme.fonts import get_fonts

from flo.render.legacy_sppm_themes import SPPM_THEMES
from flo.render.mpi_palette import MPI_COLORS
from flo.render.themes import BUILTIN_THEMES

# The mpi-theme release these colors were validated against. Bump this only after
# re-checking EXPECTED_SHARED_COLORS against the new producer tokens.
VALIDATED_MPI_THEME_VERSION = "0.2.0"

# Committed snapshot of the producer's shared colors. Comparing against the
# producer at test time would be circular, because MPI_COLORS is built from it.
EXPECTED_SHARED_COLORS = {
    "canvas": "#F6F7F5",
    "surface": "#FFFFFF",
    "ink": "#1F2933",
    "muted": "#5B6870",
    "border": "#CDD5D5",
    "primary": "#0B5D5A",
    "primary-hover": "#084946",
    "focus": "#0A7A75",
    "success": "#176B45",
    "warning": "#8A5A00",
    "danger": "#A43232",
    "info": "#1D5D88",
    "table-stripe": "#F1F4F3",
}


def test_shared_colors_match_validated_producer_snapshot():
    assert version("mpi-theme") == VALIDATED_MPI_THEME_VERSION
    assert dict(MPI_COLORS) == EXPECTED_SHARED_COLORS


def test_legacy_roles_conform_to_shared_palette():
    theme = BUILTIN_THEMES["mpi-lms"]
    assert theme.canvas_background.upper() == "#F6F7F5"
    assert theme.font_family[0] == get_fonts().serif
    for name, color in (("va", "#0B5D5A"), ("rnva", "#8A5A00"), ("nva", "#A43232")):
        assert theme.role(name).fill == color
    for name in ("va", "rnva", "nva", "decision", "queue", "unknown", "start_end"):
        shared = theme.role(name)
        legacy = getattr(SPPM_THEMES["mpi-lms"], name)
        assert (legacy.fill, legacy.border, legacy.title_fill, legacy.info_fill) == (
            shared.fill,
            shared.border,
            shared.title_text,
            shared.detail_text,
        )
