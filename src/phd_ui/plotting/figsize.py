"""Shared figure sizes, keyed by target column width.

The table in `_assets/figsize.json` is stored in **centimetres**, because that
is how journal and template column widths are specified. Matplotlib's
`figsize` argument is in **inches**, so both accessors here default to
`in_metric=False` and hand back inches ready to pass straight to
`plt.subplots(figsize=...)`. Ask for `in_metric=True` only when you actually
want centimetres (e.g. to print a size, or to compare against a template).

The point of the table is that every figure destined for the same paper,
thesis chapter or talk shares one width, so nothing is rescaled on import and
font sizes stay consistent between figures.

Document keys are named for the target column width (`single_*` = 9 cm,
`double_*` = 18 cm) with the suffix setting the height. The `slide_*` keys use
the same grammar against the slide *body box*, the area left once the title
band and the margins are taken off a 16:9 canvas. Aspect ratio is deliberately
not part of the naming: one canvas is assumed, and the reason a slide key
exists at all is the 2x point size that goes with it, not the shape of the
deck.

The widths of the document keys can be switched to a journal's own column
widths, stored in `_assets/journals.json`: pass `journal="acs"` to
`get_figsize`, or call `set_journal("acs")` once at the top of a notebook. A
journal's widths are those of the saved file, so the canvas is narrower by the
rim `save_figure` adds (`RIM_CM` on each side). The height scales with the width, so every key keeps its shape; `height_cm=` fixes
a height where one is needed. Slide keys are never affected.
"""

import logging
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from phd_ui.plotting.conversion import INCH2CM, cm_to_inches
from phd_ui.plotting.params import SAVEFIG_PAD_IN

module_dir = Path(__file__).resolve().parent.parent
asset_dir = module_dir / "_assets"

# Keys that existed before the 2026 rename, mapped to their current name. Only
# used to make the error message actionable -- these are NOT accepted as
# aliases, since silently honouring them is what let stale notebooks drift.
_RENAMED_KEYS = {
    "double_single_height": "double_single",
    "double_small": "double_short",
    "fullpage": "double_long",
    # The slide family stopped distinguishing 16:9 from 4:3 in 2026-09: both
    # decks are the same height and only the usable width differed, so the
    # keys now name how much of the slide the figure fills instead.
    "slide_16x9": "slide_full",
    "slide_4x3": "slide_full",
    "slide_tall": "slide_square",
}

# The slide canvas, in cm: PowerPoint 16:9 (13.333 x 7.5 in). The only key that
# uses it whole is `slide_full_16x9`.
SLIDE_CANVAS: Tuple[float, float] = (33.87, 19.05)

# What is left of that canvas once the title band and the margins are taken
# off, and the box every other `slide_*` key is cut from:
#
#     width   33.87 - 2 x 1.4 side margin              = 31.0
#     height  19.05 - 3.3 title band - 1.25 bottom     = 14.5
#
# The half width, `(31.0 - 2.0 gutter) / 2`, lands on 14.5 as well, so a
# half-width figure and a square one share a width and `slide_square` is
# genuinely square. `tests/test_figsize.py` checks that every slide key still
# fits in here, so the assumptions above cannot drift away from the table.
SLIDE_BODY: Tuple[float, float] = (31.0, 14.5)


logger = logging.getLogger(__name__)

# Free fonts with the same metrics as a journal font, used where the journal
# font itself is not installed (on Linux, for example); same widths, same layout.
METRIC_COMPATIBLE: Dict[str, str] = {"Arial": "Liberation Sans", "Helvetica": "Nimbus Sans"}

# The journal whose column widths the document keys use when no `journal` is
# passed. "default" is the 9 / 18 cm stored in figsize.json.
_journal: str = "default"


def get_journals() -> Dict[str, Dict[str, Any]]:
    """Every journal in `_assets/journals.json`, with all its figure rules.

    Returns
    -------
    dict of str to dict
        Journal name -> its entry. Every entry has `widths_cm` ({"single",
        "double"}); a real journal also has `source` (where the numbers come
        from) and may have `sizes_cm` (extra keys such as "toc"), `limits`
        (minimum font and line size, maximum depth, contrast), `dpi`, `fonts`
        and `chemical_structures`.
    """
    import json

    with open(asset_dir / "journals.json", "r", encoding="utf-8") as f:
        return json.load(f)


def get_journal_rules(name: Optional[str] = None) -> Dict[str, Any]:
    """The figure rules of one journal.

    Parameters
    ----------
    name : str, optional
        Journal name, e.g. "acs". `None` (default) takes the one set with
        `set_journal`.

    Returns
    -------
    dict
        The journal's entry from `_assets/journals.json`.
    """
    return _check_journal(name if name is not None else _journal)


def set_journal(name: str) -> None:
    """Make `name` the journal for every later `get_figsize` call.

    Parameters
    ----------
    name : str
        A key of `_assets/journals.json`, e.g. "acs"; "default" switches back
        to 9 / 18 cm.

    Raises
    ------
    KeyError
        If `name` is not in the table.
    """
    global _journal
    _check_journal(name)
    _journal = name


def get_journal() -> str:
    """The journal currently set with `set_journal`."""
    return _journal


def get_journal_font(name: Optional[str] = None) -> Optional[str]:
    """The first of a journal's fonts that is installed, or a metric-compatible stand-in.

    Parameters
    ----------
    name : str, optional
        Journal name. `None` (default) takes the one set with `set_journal`.

    Returns
    -------
    str or None
        A font family matplotlib can use, or `None` if the journal names no
        font ("default": the house fonts stay).
    """
    from matplotlib import font_manager

    fonts = get_journal_rules(name).get("fonts", [])
    if not fonts:
        return None
    installed = {entry.name for entry in font_manager.fontManager.ttflist}
    # A family can be installed with special cuts only (Helvetica Compressed), so the
    # list in journals.json names the font first that every Windows has in full.
    for font in fonts:
        if font in installed:
            return font
    for font in fonts:
        stand_in = METRIC_COMPATIBLE.get(font)
        if stand_in in installed:
            logger.warning("%s is not installed; using %s, which has the same metrics", font, stand_in)
            return stand_in
    raise KeyError(f"None of the journal fonts {fonts} or their stand-ins {list(METRIC_COMPATIBLE.values())} is installed.")


def _check_journal(name: str) -> Dict[str, Any]:
    # look the journal up and fail loudly with the list of known ones
    journals = get_journals()
    if name not in journals:
        raise KeyError(f"'{name}' is not a journal. Known journals: {', '.join(journals)}")
    return journals[name]


# The rim save_figure leaves around a print figure, in cm. A journal's widths
# are the widths of the saved file, so its canvas is that width minus the rim
# on both sides; the 9 / 18 cm of "default" are canvas widths, as before.
RIM_CM: float = SAVEFIG_PAD_IN * INCH2CM


def _apply_journal(
    key: str,
    size_cm: Tuple[float, float],
    widths: Dict[str, float],
    default_widths: Dict[str, float],
    rim_cm: float,
) -> Tuple[float, float]:
    # the first word of a key names its column ("single_double" is single),
    # so document keys take the journal's width and slide keys pass through;
    # the height follows the width, so the key keeps its shape
    column = key.split("_")[0]
    if column in widths:
        width = widths[column] - 2 * rim_cm
        ratio = width / default_widths[column]
        return (width, size_cm[1] * ratio)
    return size_cm


class FigsizeKeyError(KeyError):
    """Unknown figure-size key.

    A `KeyError`, so `except KeyError` still catches it, but with `__str__`
    overridden: the base class reprs its argument, which would render the
    multi-line list of available keys as one line full of literal `\\n`.
    """

    def __str__(self) -> str:
        return self.args[0]


def get_figsizes(
    in_metric: bool = False, journal: Optional[str] = None
) -> Dict[str, Tuple[float, float]]:
    """The whole figure-size table.

    Parameters
    ----------
    in_metric : bool, optional
        `False` (default) returns inches, ready for matplotlib. `True` returns
        the stored centimetres.
    journal : str, optional
        Journal whose column widths the `single_*` and `double_*` keys take,
        and whose own fixed sizes (e.g. "toc") are added. `None` (default)
        uses the one set with `set_journal`.

    Returns
    -------
    dict of str to (float, float)
        Key -> (width, height).
    """
    import json

    figsize_path = asset_dir / "figsize.json"
    with open(figsize_path, "r") as f:
        figsize = json.load(f)

    # document keys take the journal's column widths, slide keys stay
    name = journal if journal is not None else _journal
    rules = _check_journal(name)
    widths = rules["widths_cm"]
    default_widths = _check_journal("default")["widths_cm"]
    # a journal's sizes are file sizes: the canvas leaves room for the rim
    rim_cm = 0.0 if name == "default" else RIM_CM
    figsize = {
        key: _apply_journal(key, tuple(value), widths, default_widths, rim_cm)
        for key, value in figsize.items()
    }
    # a journal can bring its own fixed sizes, e.g. "toc" for the TOC graphic
    figsize.update({
        key: (value[0] - 2 * rim_cm, value[1] - 2 * rim_cm)
        for key, value in rules.get("sizes_cm", {}).items()
    })

    if in_metric:
        return {key: tuple(value) for key, value in figsize.items()}
    return {key: tuple(cm_to_inches(v) for v in value) for key, value in figsize.items()}


def get_figsize(
    key: str,
    in_metric: bool = False,
    journal: Optional[str] = None,
    height_cm: Optional[float] = None,
) -> Tuple[float, float]:
    """One figure size from the shared table.

    Parameters
    ----------
    key : str
        Table key, named for the target width: `single_*` = 9 cm (one journal
        column), `double_*` = 18 cm (full width), `slide_*` cut from the slide
        body box (`SLIDE_BODY`). The suffix sets the height.
    in_metric : bool, optional
        `False` (default) returns inches, ready for matplotlib. `True` returns
        the stored centimetres.
    journal : str, optional
        Journal whose column widths the `single_*` and `double_*` keys take,
        e.g. "acs". `None` (default) uses the one set with `set_journal`. The
        height scales with the width, so the key keeps its aspect ratio.
    height_cm : float, optional
        A fixed height in cm instead of the scaled one, for when a figure must
        keep an exact height (always cm, whatever `in_metric` says).

    Returns
    -------
    (float, float)
        Width and height.

    Raises
    ------
    KeyError
        If `key` is not in the table. The message lists every available key,
        and names the replacement if `key` is one that was renamed -- an
        unknown key is always a mistake, and used to degrade silently into
        matplotlib's default size instead of being caught.

    Examples
    --------
    >>> fig, ax = plt.subplots(figsize=get_figsize("double"))
    >>> fig, ax = plt.subplots(figsize=get_figsize("single", journal="acs"))
    """
    figsize_dict = get_figsizes(in_metric=in_metric, journal=journal)
    if key in figsize_dict:
        width, height = figsize_dict[key]
        if height_cm is not None:
            # a height given by the caller wins over the scaled one
            height = height_cm if in_metric else cm_to_inches(height_cm)
        return (width, height)

    unit = "cm" if in_metric else "in"
    available = "\n".join(
        f"    {name:<22} {w:6.2f} x {h:6.2f} {unit}"
        for name, (w, h) in figsize_dict.items()
    )
    hint = ""
    if key in _RENAMED_KEYS:
        hint = f"\n\n'{key}' was renamed to '{_RENAMED_KEYS[key]}'."
    raise FigsizeKeyError(
        f"'{key}' is not a figure-size key.{hint}\n\nAvailable keys:\n{available}"
    )
