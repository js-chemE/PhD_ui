from pathlib import Path

import pytest

from phd_ui import icons

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def test_every_icon_and_variant_is_an_svg():
    for name in icons.NAMES:
        for variant in icons.VARIANTS:
            doc = icons.svg(name, variant)
            assert doc.startswith("<svg") and doc.rstrip().endswith("</svg>"), (name, variant)


def test_cutout_uses_a_mask_only_on_disc_icons():
    discs = {"done", "further_developing", "writing_completed"}
    for name in icons.NAMES:
        has_mask = "<mask" in icons.svg(name, "cutout")
        assert has_mask == (name in discs), name
        assert "<mask" not in icons.svg(name, "filled"), name


def test_mask_ids_differ_so_icons_can_share_a_document():
    ids = {icons.svg(n, "cutout").split('mask id="')[1].split('"')[0]
           for n in ("done", "further_developing", "writing_completed")}
    assert len(ids) == 3


def test_unknown_names_raise():
    with pytest.raises(KeyError):
        icons.svg("finished")
    with pytest.raises(KeyError):
        icons.svg("done", "outline")


def test_export_writes_svg_and_png_for_everything(tmp_path: Path):
    written = icons.export(tmp_path, dpi=72.0)
    assert len(written) == 2 * len(icons.NAMES) * len(icons.VARIANTS)
    for f in written:
        head = f.read_bytes()[:16]
        assert head.startswith(PNG_MAGIC) if f.suffix == ".png" else head.startswith(b"<svg")
