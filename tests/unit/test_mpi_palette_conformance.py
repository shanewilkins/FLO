"""FLO consumes presentation values from the installed MPI producer."""

from mpi_theme.fonts import get_fonts
from mpi_theme.presentation import tokens

from flo.render.legacy_sppm_themes import SPPM_THEMES
from flo.render.mpi_palette import MPI_COLORS
from flo.render.themes import BUILTIN_THEMES


def test_installed_producer_and_legacy_roles_conform():
    shared_tokens = tokens()
    assert {
        name.removeprefix("--mpi-"): value.upper()
        for name, value in shared_tokens.items()
        if value.startswith("#")
    } == MPI_COLORS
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
