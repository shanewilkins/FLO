"""Adapt the installed MPI theme's palette and font configuration for FLO."""

import csv
from types import MappingProxyType

from mpi_theme.fonts import get_fonts
from mpi_theme.presentation import tokens

_mpi_tokens = tokens()
MPI_COLORS = MappingProxyType(
    {
        name.removeprefix("--mpi-"): value.upper()
        for name, value in _mpi_tokens.items()
        if value.startswith("#")
    }
)

_primary_font = get_fonts().serif
_body_font_stack = next(
    csv.reader([_mpi_tokens["--mpi-font-body"]], skipinitialspace=True)
)
# The distributed font uses this family name when installed as an OpenType font.
_installed_family = ("Linux Libertine O",) if _primary_font == "Linux Libertine" else ()
MPI_FONT_FAMILY = (_primary_font, *_installed_family, *_body_font_stack[1:])
