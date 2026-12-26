"""
Check a figure against the print rules of a journal.

The rules (minimum text size, minimum line width) come from the journal's
entry in `_assets/journals.json`, read through `figsize.get_journal_rules`.
A journal without `limits` (the "default" entry) is not checked. Sizes are
read in points as the figure stands, so the check is only meaningful for a
figure made at its final print size, which `get_figsize` guarantees.
"""

from typing import Optional

from matplotlib.collections import LineCollection
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.text import Text

from phd_ui.plotting.figsize import get_journal, get_journal_rules

# linestyles under which a Line2D draws no line, only markers
_NO_LINE = {"None", "none", "", " "}


def _text_sizes(fig: Figure) -> list[float]:
    # font sizes of every visible, non-empty text in the figure, in pt
    return [
        t.get_fontsize()
        for t in fig.findobj(Text)
        if t.get_visible() and t.get_text().strip()
    ]


def _line_widths(fig: Figure) -> dict[str, list[float]]:
    # widths of everything printed as a line, grouped by what it is, in pt
    widths: dict[str, list[float]] = {"data lines": [], "spines": [], "ticks": [], "grid lines": []}
    for ax in fig.axes:
        if not ax.get_visible():
            continue
        for line in ax.get_lines():
            if line.get_visible() and line.get_linestyle() not in _NO_LINE and line.get_linewidth() > 0:
                widths["data lines"].append(line.get_linewidth())
        for coll in ax.collections:
            if isinstance(coll, LineCollection) and coll.get_visible():
                widths["data lines"].extend(w for w in coll.get_linewidths() if w > 0)
        for spine in ax.spines.values():
            if spine.get_visible() and spine.get_linewidth() > 0:
                widths["spines"].append(spine.get_linewidth())
        for axis in (ax.xaxis, ax.yaxis):
            for tick in axis.get_major_ticks() + axis.get_minor_ticks():
                for mark in (tick.tick1line, tick.tick2line):
                    if mark.get_visible() and mark.get_markeredgewidth() > 0:
                        widths["ticks"].append(mark.get_markeredgewidth())
                grid: Line2D = tick.gridline
                if grid.get_visible() and grid.get_linewidth() > 0:
                    widths["grid lines"].append(grid.get_linewidth())
    return widths


def check_journal_rules(fig: Figure, journal: Optional[str] = None) -> list[str]:
    """
    List where a figure breaks a journal's minimum text size or line width.

    Parameters
    ----------
    fig : Figure
        Figure to check, at its final print size.
    journal : str, optional
        Journal to check against, e.g. "acs". `None` (default) takes the one
        set with `set_journal`.

    Returns
    -------
    list of str
        One entry per kind of problem, empty when the figure complies or the
        journal sets no limits.
    """
    name = journal if journal is not None else get_journal()
    limits = get_journal_rules(name).get("limits", {})
    problems: list[str] = []

    min_font = limits.get("min_font_pt")
    if min_font is not None:
        small = [s for s in _text_sizes(fig) if s < min_font]
        if small:
            problems.append(
                f"{len(small)} text(s) down to {min(small):.2g} pt, below the {name} minimum of {min_font} pt"
            )

    min_line = limits.get("min_line_pt")
    if min_line is not None:
        for kind, widths in _line_widths(fig).items():
            thin = [w for w in widths if w < min_line]
            if thin:
                problems.append(
                    f"{len(thin)} {kind} down to {min(thin):.2g} pt, below the {name} minimum of {min_line} pt"
                )
    return problems
