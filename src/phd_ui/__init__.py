import phd_ui.fonts as fonts
import phd_ui.plotting as plotting
import phd_ui.colors as colors
import phd_ui.text as text
import phd_ui.sketch as sketch
import phd_ui.structure as structure
import phd_ui.logos as logos
import phd_ui.icons as icons

import matplotlib.pyplot as plt
from pathlib import Path

__all__ = [
    "fonts",
    "plotting",
    "colors",
    "text",
    "sketch",
    "structure",
    "logos",
    "icons",
]

BASE_DIR = Path(__file__).resolve().parent
FONTS_DIR = BASE_DIR / "_assets" / "fonts"

def initialize() -> None:
    """
    Initialize ``phd_ui`` for use in a script.

    Registers the bundled fonts with Matplotlib's font manager and
    applies the default ``"single"`` rcParams preset.

    Raises
    ------
    FileNotFoundError
        If the bundled font directory is missing (a broken install).
    RuntimeError
        If that directory holds no font files.
    """
    fonts.load_fonts(FONTS_DIR)
    plt.rcParams.update(plotting.PARAMS["single"])
