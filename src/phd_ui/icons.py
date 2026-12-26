"""Status icons for slides: where a project or a piece of writing stands.

Six round icons, drawn as plain SVG in a 100 x 100 box, colours from
``phd_ui.colors.scheme`` (the ``.line`` tone of each family):

=====================  ======  =========================================
name                   colour  look
=====================  ======  =========================================
``done``               green   filled disc, check
``ongoing``            amber   ring, right half filled
``not_started``        grey    dashed ring, empty
``further_developing`` purple  filled disc, arrow up and out
``writing_planned``    blue    dashed ring, pencil outline
``writing_completed``  blue    filled disc, pencil
=====================  ======  =========================================

Every state also differs in shape (empty, half, full, dashed), so the set
still reads in greyscale and for colour-blind viewers.

Two variants per icon:

- ``"filled"``: the check, arrow and pencil on a disc are white.
- ``"cutout"``: those white parts are cut out (transparent), so the slide
  background shows through. Done with an SVG mask; insert the PNG where a
  program does not draw SVG masks. Ring icons have no white parts and look
  the same in both variants.

``export(directory)`` writes every icon in both variants as SVG and PNG;
``example/status_icons.py`` runs it into the figure dump.
"""

from collections.abc import Callable
from pathlib import Path

from phd_ui.colors.scheme import AMBER, BLUE, GREEN, GREY, PURPLE

#: Icon names, in the order they are usually shown.
NAMES: tuple[str, ...] = (
    "done",
    "ongoing",
    "not_started",
    "further_developing",
    "writing_planned",
    "writing_completed",
)

#: The two variants, see the module docstring.
VARIANTS: tuple[str, ...] = ("filled", "cutout")

_R: float = 44.0   # ring radius in the 100 x 100 box
_SW: float = 7.0   # ring stroke width
_DISC_R: float = _R + _SW / 2  # a filled disc covers the ring's outer edge

# 14 dashes of 8 + gap, starting at 12 o'clock, so the seam is invisible
_DASH: str = 'stroke-dasharray="8 11.747" stroke-linecap="round" transform="rotate(-90 50 50)"'

# Pencil along the x axis, tip on the left, turned 45 degrees so it points down-left.
_PENCIL_TURN: str = 'transform="rotate(-45 50 50)"'
_PENCIL_OUTLINE: str = "M22,50 L36,41 L78,41 L78,59 L36,59 Z"


def _check(ink: str) -> str:
    """Check mark stroke in colour ``ink``."""
    return (f'<polyline points="28,52 43,67 72,36" fill="none" stroke="{ink}" '
            'stroke-width="9.5" stroke-linecap="round" stroke-linejoin="round"/>')


def _arrow(ink: str) -> str:
    """Arrow pointing up and to the right, in colour ``ink``."""
    return (f'<path d="M32,68 L67,33 M43,33 L67,33 L67,57" fill="none" stroke="{ink}" '
            'stroke-width="9.5" stroke-linecap="round" stroke-linejoin="round"/>')


def _pencil_solid(ink: str, bg: str) -> str:
    """Solid pencil in ``ink``, with tip line, ferrule line and lead in ``bg``."""
    return (f'<g {_PENCIL_TURN}>'
            f'<path d="{_PENCIL_OUTLINE}" fill="{ink}" stroke="{ink}" stroke-width="3" stroke-linejoin="round"/>'
            f'<path d="M36,40 L36,60 M67,40 L67,60" stroke="{bg}" stroke-width="3"/>'
            f'<path d="M21,50 L28.5,45.2 L28.5,54.8 Z" fill="{bg}"/>'
            '</g>')


def _pencil_line(ink: str) -> str:
    """Pencil drawn as an outline in ``ink``."""
    return (f'<g {_PENCIL_TURN} fill="none" stroke="{ink}" stroke-width="5" '
            'stroke-linejoin="round" stroke-linecap="round">'
            f'<path d="{_PENCIL_OUTLINE}"/>'
            '<path d="M36,41 L36,59 M67,41 L67,59"/>'
            '</g>')


def _disc(name: str, colour: str, glyph: Callable[[str, str], str], variant: str) -> str:
    """
    Filled disc with a glyph on it.

    ``glyph(ink, bg)`` returns the glyph's SVG: on the filled variant ink is
    white and bg the disc colour; in the cutout mask ink is black (cut away)
    and bg white (kept).
    """
    if variant == "filled":
        return f'<circle cx="50" cy="50" r="{_DISC_R}" fill="{colour}"/>' + glyph("#ffffff", colour)
    mask_id = f"cut-{name}"  # unique per icon, so several icons can share one document
    return (f'<defs><mask id="{mask_id}" maskUnits="userSpaceOnUse" x="0" y="0" width="100" height="100">'
            '<rect width="100" height="100" fill="#ffffff"/>'
            f'{glyph("#000000", "#ffffff")}</mask></defs>'
            f'<circle cx="50" cy="50" r="{_DISC_R}" fill="{colour}" mask="url(#{mask_id})"/>')


def _body(name: str, variant: str) -> str:
    """SVG elements of one icon."""
    if name == "done":
        return _disc(name, GREEN.line, lambda ink, bg: _check(ink), variant)
    if name == "further_developing":
        return _disc(name, PURPLE.line, lambda ink, bg: _arrow(ink), variant)
    if name == "writing_completed":
        return _disc(name, BLUE.line, _pencil_solid, variant)
    if name == "ongoing":
        return (f'<circle cx="50" cy="50" r="{_R}" fill="none" stroke="{AMBER.line}" stroke-width="{_SW}"/>'
                f'<path d="M50,50 L50,{50 - _R} A{_R},{_R} 0 0,1 50,{50 + _R} Z" fill="{AMBER.line}"/>')
    if name == "not_started":
        return f'<circle cx="50" cy="50" r="{_R}" fill="none" stroke="{GREY.line}" stroke-width="{_SW}" {_DASH}/>'
    if name == "writing_planned":
        return (f'<circle cx="50" cy="50" r="{_R}" fill="none" stroke="{BLUE.line}" stroke-width="{_SW}" {_DASH}/>'
                + _pencil_line(BLUE.line))
    raise KeyError(f"no status icon {name!r}; available: {NAMES}")


def svg(name: str, variant: str = "filled", size_mm: float = 30.0) -> str:
    """
    One status icon as an SVG document.

    Parameters
    ----------
    name : str
        One of ``NAMES``.
    variant : str, default "filled"
        ``"filled"`` (white check, arrow, pencil) or ``"cutout"`` (those parts
        transparent).
    size_mm : float, default 30.0
        Width and height written into the SVG. It scales freely; 30 mm is a
        large icon on a 16:9 slide.

    Returns
    -------
    str
        The SVG document.

    Raises
    ------
    KeyError
        If ``name`` or ``variant`` is unknown.
    """
    if variant not in VARIANTS:
        raise KeyError(f"no variant {variant!r}; available: {VARIANTS}")
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" '
            f'width="{size_mm}mm" height="{size_mm}mm">{_body(name, variant)}</svg>\n')


def export(directory: Path | str, size_mm: float = 30.0, dpi: float = 900.0) -> list[Path]:
    """
    Write every status icon in both variants as SVG and PNG.

    Files are named ``status_<name>_<variant>.svg`` / ``.png``. The PNG is
    transparent and rendered with ``sketch.scene.svg_to_png`` (resvg).

    Parameters
    ----------
    directory : pathlib.Path or str
        Output folder, created if missing.
    size_mm : float, default 30.0
        Icon size, see ``svg``.
    dpi : float, default 900.0
        PNG resolution; 30 mm at 900 dpi gives about 1060 px.

    Returns
    -------
    list[pathlib.Path]
        Every file written.
    """
    from phd_ui.sketch.scene import svg_to_png

    out = Path(directory)
    out.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for name in NAMES:
        for variant in VARIANTS:
            doc = svg(name, variant, size_mm)
            stem = out / f"status_{name}_{variant}"
            stem.with_suffix(".svg").write_text(doc, encoding="utf-8")
            stem.with_suffix(".png").write_bytes(svg_to_png(doc, dpi=dpi))
            written += [stem.with_suffix(".svg"), stem.with_suffix(".png")]
    return written
