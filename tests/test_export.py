"""save_figure leaves the active preset's rim around the file."""

from pathlib import Path

import matplotlib.pyplot as plt
from PIL import Image

from phd_ui.plotting import save_figure, update_params_string


def _width_px(key: str, tmp_path: Path) -> int:
    """Save an empty-axes figure under preset `key` and return the PNG width in px."""
    update_params_string(key)
    fig, ax = plt.subplots()
    save_figure(fig, tmp_path, key, as_pdf=False, check=False, slide=False)
    plt.close(fig)
    with Image.open(tmp_path / f"{key}.png") as im:
        return im.width


def test_slide_rim_is_the_preset_rim(tmp_path: Path) -> None:
    # the file is the canvas plus 2 x rim; on a slide key the rim is doubled
    for key in ("single", "slide"):
        update_params_string(key)
        canvas_in = plt.rcParams["figure.figsize"][0]
        rim_in = plt.rcParams["savefig.pad_inches"]
        expected = round((canvas_in + 2 * rim_in) * 300)
        assert abs(_width_px(key, tmp_path) - expected) <= 2
