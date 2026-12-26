"""
Name a curve on the curve itself.

A direct label replaces a legend entry and is read where the eye already is,
but only if it sits well: on a stretch where the curve is nearly straight, clear
of every other line, marker and text, inside the axes, and upright. Getting that
by hand means rotating, nudging and re-checking distances. Here it is a search.

Every label is placed in three steps, all in display space (pixels), after the
layout is frozen:

1. **Candidates.** The curve is resampled at equal arclength. A window as long
   as the label slides along it, and every window gives one candidate per
   allowed side (on the line, above, below, past an end) and per allowed form
   (one rigid text, or text bent glyph by glyph along the curve). What the
   caller allows (`slide`, `rotate`, `bend`, `side`, `align`, `max_angle`)
   decides which candidates exist at all.
2. **Constraints and cost.** A candidate that leaves the axes, overlaps another
   artist, crosses its own curve, or (rigid on the line) drifts off a curve
   that bends under it, is infeasible. The feasible ones are ranked by a
   weighted sum of soft terms: distance from the requested spot, tilt, how far
   the curve deviates from a rigid label, total turning and inflections of a
   bent one, and clearance to the nearest obstacle.
3. **Drawing.** The cheapest candidate is drawn as one `Text`, or one `Text`
   per glyph when bent. On the line, the curve is broken around the label
   (`knockout="gap"`) or the text gets a halo in the axes colour
   (`knockout="halo"`).

The constraints are the cartographers' rules for labelling a line, as Imhof
(1975) set them out and Wolff et al. formalised them for maps (Utrecht
University report UU-CS-2001-44): hard, the label keeps a set distance from
the line, bends no tighter than a given radius and crosses neither itself nor
the line; soft, it stays close to the line, has few inflections, is as
straight as possible and as horizontal as possible. The greedy order of
`label_lines` (most constrained label first) is the usual heuristic of point
labelling; nothing here tries a global optimum, which a figure with a handful
of curves does not need.
"""

from __future__ import annotations

import itertools
import warnings
from collections.abc import Sequence
from dataclasses import dataclass, field

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import patheffects
from matplotlib.collections import PathCollection
from matplotlib.lines import Line2D
from matplotlib.text import Text
from matplotlib.transforms import IdentityTransform

SIDES = ("on", "above", "below", "start", "end")
ALIGNS = ("center", "left", "right")
KNOCKOUTS = ("gap", "halo", "none")

WEIGHTS: dict[str, float] = {
    "target": 3.0,        # distance from the requested spot, per axes diagonal
    "angle": 1.0,         # tilt, per 90 degrees (S4: as horizontal as possible)
    "deviation": 2.0,     # rigid label: curve off the text centre line, per text height (S1)
    "turning": 1.0,       # bent label: total turning, per radian (S3: as straight as possible)
    "inflection": 1.0,    # bent label: per inflection (S2: few inflections)
    "bent": 0.5,          # a bent label at all, which reads slower than a rigid one
    "clearance": 1.0,     # nearest obstacle closer than three clearances
    "ambiguity": 2.0,     # another line nearer the label than its own curve (Imhof: identify the feature)
    "side": 0.2,          # per place in the `side` sequence, so the first listed side wins ties
}
"""Cost weights. Pass ``weights={...}`` to override some of them for one call."""

_HARD = 1.0e3
"""Cost of one violated hard constraint; large enough that any feasible candidate wins."""


# ---------------------------------------------------------------------------
# result
# ---------------------------------------------------------------------------
@dataclass
class CurveLabel:
    """
    A label placed by `draw_curve_label`.

    Attributes
    ----------
    texts : list of matplotlib.text.Text
        The drawn texts: one for a rigid label, one per glyph (or per maths
        run) for a bent one.
    side : str
        Where it ended up: ``"on"``, ``"above"``, ``"below"``, ``"start"``,
        ``"end"``.
    bent : bool
        Whether the text follows the curve glyph by glyph.
    angle : float
        Mean rotation in degrees, on screen.
    cost : float
        Total cost of the chosen candidate.
    terms : dict
        The weighted cost terms that add up to `cost`.
    violations : tuple of str
        Hard constraints the chosen candidate breaks. Empty unless nothing
        feasible was found, in which case a warning was issued too.
    boxes : list of tuple
        One ``(centre_xy, u, half_width, half_height)`` per piece, display
        pixels, the footprint used for collisions and the gap.
    considered : list of tuple
        Every candidate scored, as ``(start_px, side, bent, cost, feasible)``,
        for inspecting the search.
    """

    texts: list[Text]
    side: str
    bent: bool
    angle: float
    cost: float
    terms: dict[str, float]
    violations: tuple[str, ...]
    boxes: list[tuple]
    considered: list[tuple] = field(repr=False, default_factory=list)
    _line: Line2D | None = field(repr=False, default=None)
    _line_data: tuple | None = field(repr=False, default=None)

    @property
    def text(self) -> Text:
        """The first (for a rigid label, the only) text."""
        return self.texts[0]

    def remove(self) -> None:
        """Take the label off the axes and give the line back its data."""
        for t in self.texts:
            t.remove()
        if self._line is not None and self._line_data is not None:
            self._line.set_data(*self._line_data)
        self.texts = []


# ---------------------------------------------------------------------------
# measuring text
# ---------------------------------------------------------------------------
def _split_pieces(text: str) -> list[str]:
    """Glyph-sized pieces of `text`; a ``$...$`` maths run stays one piece."""
    pieces, i = [], 0
    while i < len(text):
        if text[i] == "$":
            j = text.find("$", i + 1)
            if j < 0:
                j = len(text) - 1
            pieces.append(text[i:j + 1])
            i = j + 1
        else:
            pieces.append(text[i])
            i += 1
    return pieces


def _measure(fig, renderer, s: str, props: dict) -> tuple[float, float, float]:
    """Width, height and descent of `s` in pixels, as matplotlib renders it."""
    t = fig.text(0, 0, s, transform=IdentityTransform(), ha="left", va="baseline",
                 rotation=0, **props)
    box = t.get_window_extent(renderer=renderer)
    t.remove()
    return box.width, box.height, -box.y0


def _measure_label(fig, renderer, text: str, props: dict):
    """Total size, descent, and the pieces with their centres along the label.

    Piece positions come from the width of each prefix, so kerning and the
    advance of spaces are what the renderer itself uses. A trailing space adds
    no ink, so a prefix is measured with a sentinel bar behind it.
    """
    width, height, descent = _measure(fig, renderer, text, props)
    bar = _measure(fig, renderer, "|", props)[0]
    pieces = _split_pieces(text)
    edges, prefix = [0.0], ""
    for p in pieces:
        prefix += p
        edges.append(_measure(fig, renderer, prefix + "|", props)[0] - bar)
    edges = np.asarray(edges)
    edges *= width / edges[-1] if edges[-1] > 0 else 1.0
    centres = 0.5 * (edges[:-1] + edges[1:])
    widths = np.diff(edges)
    keep = [i for i, p in enumerate(pieces) if p.strip()]
    return width, height, descent, [pieces[i] for i in keep], centres[keep], widths[keep]


# ---------------------------------------------------------------------------
# curve geometry
# ---------------------------------------------------------------------------
@dataclass
class _Run:
    """One finite stretch of the curve, resampled at equal arclength (pixels)."""

    P: np.ndarray       # points, (m, 2)
    s: np.ndarray       # arclength, (m,)
    T: np.ndarray       # unit tangent, smoothed, forward
    kappa: np.ndarray   # signed curvature, left turn positive, smoothed


def _smooth(values: np.ndarray, width: int) -> np.ndarray:
    if width < 2 or values.shape[0] < width:
        return values
    kernel = np.ones(width) / width
    pad = width // 2
    padded = np.pad(values, [(pad, width - 1 - pad)] + [(0, 0)] * (values.ndim - 1), mode="edge")
    if values.ndim == 1:
        return np.convolve(padded, kernel, mode="valid")
    return np.column_stack([np.convolve(padded[:, k], kernel, mode="valid") for k in range(values.shape[1])])


def _runs(points: np.ndarray, step: float, smooth_px: float) -> list[_Run]:
    """Split at non-finite points, resample each stretch, add tangent and curvature."""
    finite = np.all(np.isfinite(points), axis=1)
    runs, start = [], None
    for i, ok in enumerate(np.append(finite, False)):
        if ok and start is None:
            start = i
        elif not ok and start is not None:
            if i - start >= 2:
                runs.append(points[start:i])
            start = None
    out = []
    for pts in runs:
        seg = np.hypot(*np.diff(pts, axis=0).T)
        keep = np.concatenate([[True], seg > 1e-9])
        pts = pts[keep]
        if len(pts) < 2:
            continue
        s_raw = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))])
        s = np.arange(0.0, s_raw[-1] + 0.5 * step, step)
        s[-1] = min(s[-1], s_raw[-1])
        P = np.column_stack([np.interp(s, s_raw, pts[:, 0]), np.interp(s, s_raw, pts[:, 1])])
        if len(P) < 3:
            continue
        w = max(1, int(round(smooth_px / step)))
        d = np.gradient(P, axis=0)
        T = _smooth(d, w)
        T /= np.maximum(np.hypot(*T.T), 1e-12)[:, None]
        theta = np.unwrap(np.arctan2(T[:, 1], T[:, 0]))
        kappa = _smooth(np.gradient(theta, s), w)
        out.append(_Run(P, s, T, kappa))
    return out


def _interp(run: _Run, s: np.ndarray, arr: np.ndarray) -> np.ndarray:
    if arr.ndim == 1:
        return np.interp(s, run.s, arr)
    return np.column_stack([np.interp(s, run.s, arr[:, k]) for k in range(arr.shape[1])])


# ---------------------------------------------------------------------------
# obstacles
# ---------------------------------------------------------------------------
def _densify(D: np.ndarray, step: float) -> np.ndarray:
    """Display polyline with no segment longer than `step`, NaN breaks kept."""
    out = [D[:1]]
    for a, b in zip(D[:-1], D[1:]):
        if not (np.all(np.isfinite(a)) and np.all(np.isfinite(b))):
            out.append(b[None])
            continue
        n = max(1, int(np.ceil(np.hypot(*(b - a)) / step)))
        t = np.linspace(0, 1, n + 1)[1:, None]
        out.append(a + t * (b - a))
    return np.concatenate(out)


def _same_curve(line: Line2D, x: np.ndarray, y: np.ndarray) -> bool:
    lx = np.asarray(line.get_xdata(), dtype=float)
    ly = np.asarray(line.get_ydata(), dtype=float)
    return lx.shape == x.shape and np.allclose(lx, x, equal_nan=True) and np.allclose(ly, y, equal_nan=True)


LINE, MARK, BOX = 0, 1, 2
"""Obstacle kinds: a line can be crossed under a halo, a marker or a text box cannot."""


def _obstacles(ax, avoid, own: Line2D | None, x, y, exclude_texts, px: float):
    """Display points to stay clear of, each with a radius in pixels and a kind."""
    if avoid is None:
        return np.empty((0, 2)), np.empty(0), np.empty(0, dtype=int)
    if isinstance(avoid, str):
        if avoid != "auto":
            raise ValueError("avoid must be 'auto', None or a list of artists")
        artists = [*ax.lines, *ax.collections, *ax.texts]
        legend = ax.get_legend()
        if legend is not None:
            artists.append(legend)
    else:
        artists = list(avoid)

    pts, rad, kind = [], [], []
    renderer = ax.figure.canvas.get_renderer()
    for a in artists:
        if not a.get_visible() or a is own or a in exclude_texts:
            continue
        if isinstance(a, Line2D):
            if own is None and _same_curve(a, x, y):
                continue
            D = a.get_transform().transform(a.get_xydata())
            if a.get_linestyle() not in ("None", "none", "", " ") and len(D) > 1:
                dense = _densify(D, 1.5 * px)
                pts.append(dense)
                rad.append(np.full(len(dense), 0.5 * a.get_linewidth() * px))
                kind.append(np.full(len(dense), LINE))
            if a.get_marker() not in (None, "None", "none", "", " "):
                pts.append(D)
                rad.append(np.full(len(D), 0.5 * a.get_markersize() * px))
                kind.append(np.full(len(D), MARK))
        elif isinstance(a, PathCollection):
            off = np.ma.filled(np.ma.asarray(a.get_offsets(), dtype=float), np.nan)
            if len(off) == 0:
                continue
            D = np.asarray(a.get_offset_transform().transform(off))
            sizes = np.resize(a.get_sizes() if len(a.get_sizes()) else [36.0], len(D))
            pts.append(D)
            rad.append(0.5 * np.sqrt(sizes) * px)
            kind.append(np.full(len(D), MARK))
        elif isinstance(a, Text) or isinstance(a, mpl.legend.Legend):
            if isinstance(a, Text) and not a.get_text().strip():
                continue
            box = a.get_window_extent(renderer=renderer)
            gx = np.linspace(box.x0, box.x1, max(2, int(box.width / (1.5 * px)) + 1))
            gy = np.linspace(box.y0, box.y1, max(2, int(box.height / (1.5 * px)) + 1))
            g = np.array(np.meshgrid(gx, gy)).reshape(2, -1).T
            pts.append(g)
            rad.append(np.zeros(len(g)))
            kind.append(np.full(len(g), BOX))
    if not pts:
        return np.empty((0, 2)), np.empty(0), np.empty(0, dtype=int)
    P = np.asarray(np.concatenate(pts), dtype=float)
    R = np.asarray(np.concatenate(rad), dtype=float)
    K = np.concatenate(kind)
    ok = np.all(np.isfinite(P), axis=1)
    return P[ok], R[ok], K[ok]


def _box_distance(C, U, a, b, pts, rad) -> np.ndarray:
    """Distance from each box (centre C, axis U, half sizes a, b) to its nearest point."""
    if len(pts) == 0:
        return np.full(len(C), np.inf)
    N = np.column_stack([-U[:, 1], U[:, 0]])
    rel = pts[None, :, :] - C[:, None, :]
    du = np.abs(np.einsum("mkj,mj->mk", rel, U)) - a[:, None]
    dn = np.abs(np.einsum("mkj,mj->mk", rel, N)) - b[:, None]
    d = np.hypot(np.maximum(du, 0), np.maximum(dn, 0)) - rad[None, :]
    inside = (du < 0) & (dn < 0)
    d = np.where(inside, -1.0, d)
    return d.min(axis=1)


def _penetration(C, U, a, b, pts, rad) -> float:
    """Deepest reach of any point into any box, in pixels (0 when nothing is inside)."""
    N = np.column_stack([-U[:, 1], U[:, 0]])
    rel = pts[None, :, :] - C[:, None, :]
    du = a[:, None] + rad[None, :] - np.abs(np.einsum("mkj,mj->mk", rel, U))
    dn = b[:, None] + rad[None, :] - np.abs(np.einsum("mkj,mj->mk", rel, N))
    return float(np.max(np.minimum(du, dn).clip(min=0.0), initial=0.0))


def _corners(C, U, a, b) -> np.ndarray:
    N = np.column_stack([-U[:, 1], U[:, 0]])
    signs = np.array([[1, 1], [1, -1], [-1, 1], [-1, -1]])
    return np.concatenate([C + sa * a[:, None] * U + sb * b[:, None] * N for sa, sb in signs])


# ---------------------------------------------------------------------------
# the search
# ---------------------------------------------------------------------------
def _rightwards(u: np.ndarray) -> tuple[np.ndarray, bool]:
    flip = u[0] < 0 or (u[0] == 0 and u[1] < 0)
    return (-u if flip else u), flip


def draw_curve_label(
    ax: plt.Axes,
    x,
    y,
    text: str,
    *,
    at_x: float | None = None,
    at_fraction: float | None = None,
    slide: bool | None = None,
    side: str | Sequence[str] | None = None,
    align: str = "center",
    rotate: bool = True,
    bend: bool | str = False,
    offset: float | None = None,
    max_angle: float = 90.0,
    max_deviation: float = 0.3,
    min_radius: float = 1.0,
    line: Line2D | None = None,
    knockout: str = "gap",
    gap_pad: float = 3.0,
    avoid=  "auto",
    clearance: float = 2.0,
    margin: float = 3.0,
    weights: dict[str, float] | None = None,
    **text_kwargs,
) -> CurveLabel:
    """
    Name a curve on the curve itself, placed by a constrained search.

    The label is put where it reads best among the places the caller allows:
    every allowed spot along the curve, side and form is scored (see the
    module docstring) and the cheapest feasible one is drawn. The switches
    below only add or remove candidates, so "may it slide", "may it rotate",
    "may it bend" are each one argument.

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        Axes holding the curve. Lay it out and freeze it first (see Notes).
    x, y : array-like
        The curve in data coordinates, same length. NaN splits it.
    text : str
        Label. A ``$...$`` maths run is kept rigid when the label bends.
    at_x : float, optional
        Preferred spot: the curve point nearest this data x.
    at_fraction : float, optional
        Preferred spot as a fraction of the curve's on-screen length, 0 to 1.
        Ignored when `at_x` is given. With neither, the label goes wherever it
        reads best.
    slide : bool, optional
        Whether the label may move along the curve away from the preferred
        spot (paying the ``target`` cost). Default: False when `at_x` is
        given, which keeps a pinned label pinned, True otherwise.
    side : str or sequence of str, optional
        Where the label may sit: ``"on"`` (centred on the line, which is
        broken or haloed under it, see `knockout`), ``"above"``, ``"below"``
        (on screen), ``"start"``, ``"end"`` (past that end of the curve), or a
        sequence of these to choose from, earlier ones winning ties;
        ``"auto"`` is ``("on", "above", "below")``. Default: from `offset`'s
        sign, ``"on"`` without one.
    align : {"center", "left", "right"}, optional
        Which part of the label sits at the preferred spot: its middle, its
        start, or its end, as read. Default ``"center"``.
    rotate : bool, optional
        Follow the slope of the curve. False keeps the text horizontal, which
        only works on flat stretches for ``side="on"``. Default True.
    bend : bool or "auto", optional
        True bends the text along the curve glyph by glyph; ``"auto"`` tries
        rigid and bent and takes the cheaper (a bent label pays the ``bent``
        cost). Default False.
    offset : float, optional
        Distance from the curve to the text centre line in points, positive
        above. Default: half the text height plus `gap_pad` for
        ``"above"``/``"below"``, measured from the furthest point of the curve
        under a rigid label, so a bulge does not reach into it.
    max_angle : float, optional
        Steepest allowed rotation in degrees. Default 90.
    max_deviation : float, optional
        Rigid label on the line: largest distance of the curve from the text
        centre line under the label, in text heights. Default 0.3.
    min_radius : float, optional
        Bent label: tightest bend, as curvature radius in text heights.
        Default 1.0, about where the glyphs on the inside of a bend start to
        crowd.
    line : matplotlib.lines.Line2D, optional
        The artist drawing this curve. With ``knockout="gap"`` its data is
        rewritten with a NaN gap under the label. Not given, the curve is not
        touched (an artist with the same data is still recognised as the
        curve itself, not an obstacle).
    knockout : {"gap", "halo", "none"}, optional
        How a line under the label gets out of the way: broken (needs
        `line`), a halo in the axes colour around the glyphs (also clears
        other lines crossing the label), or not at all. Default ``"gap"``.
    gap_pad : float, optional
        Room between text and line in points: around a gap, the halo width,
        and between curve and text for ``"above"``/``"below"``. Default 3.
    avoid : "auto", None or list of artists, optional
        What to keep clear of. ``"auto"``: every line, scatter, text and the
        legend in `ax`. Default ``"auto"``.
    clearance : float, optional
        Smallest distance to an obstacle, in points. Default 2.
    margin : float, optional
        Smallest distance to the axes edge, in points. Default 3.
    weights : dict, optional
        Overrides for `WEIGHTS`, this call only.
    **text_kwargs
        Text properties (``color``, ``fontsize``, ``zorder``,
        ``path_effects``, ...).

    Returns
    -------
    CurveLabel
        The drawn texts and the chosen placement; ``.text`` is the (first)
        `Text`, ``.remove()`` undoes it.

    Raises
    ------
    ValueError
        If `x` and `y` differ in shape or hold fewer than two finite points,
        or an option is not one of its listed values.

    Warns
    -----
    UserWarning
        If no allowed candidate is feasible. The least bad one is drawn and
        its broken constraints are in ``.violations``.

    Notes
    -----
    Everything is measured from rendered geometry, so the axes must be laid
    out already: call ``fig.canvas.draw()`` and ``plotting.freeze_layout(fig)``
    first, or the label is placed for a panel that then moves. Labels drawn
    earlier are obstacles for later ones; `label_lines` places several in the
    order that leaves each the most room.
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if x.shape != y.shape:
        raise ValueError("x and y must have the same shape")
    if np.count_nonzero(np.isfinite(x) & np.isfinite(y)) < 2:
        raise ValueError("a curve needs at least two finite points")
    if align not in ALIGNS:
        raise ValueError(f"align must be one of {ALIGNS}")
    if knockout not in KNOCKOUTS:
        raise ValueError(f"knockout must be one of {KNOCKOUTS}")
    if bend not in (True, False, "auto"):
        raise ValueError("bend must be True, False or 'auto'")

    if side is None:
        side = "on" if not offset else ("above" if offset > 0 else "below")
    if isinstance(side, str):
        sides = ("on", "above", "below") if side == "auto" else (side,)
    else:
        sides = tuple(side)
    for sd in sides:
        if sd not in SIDES:
            raise ValueError(f"side must be one of {SIDES} or 'auto', not {sd!r}")
    if offset is not None and len(sides) > 1:
        raise ValueError("an explicit offset fixes the side; give one side or no offset")
    if slide is None:
        slide = at_x is None
    w = {**WEIGHTS, **(weights or {})}
    forms = {False: (False,), True: (True,), "auto": (False, True)}[bend]

    fig = ax.figure
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    px = fig.dpi / 72.0
    pad, clear, edge = gap_pad * px, clearance * px, margin * px

    props = {k: v for k, v in text_kwargs.items() if k not in ("ha", "va", "horizontalalignment",
                                                               "verticalalignment", "rotation",
                                                               "rotation_mode")}
    W, H, descent, pieces, centres, widths = _measure_label(fig, renderer, text, props)
    base_off = -0.5 * H + descent  # from box centre line to baseline, along the normal

    step = 0.5 * px
    D = ax.transData.transform(np.column_stack([x, y]))
    runs = _runs(D, step, smooth_px=0.5 * H)
    if not runs:
        raise ValueError("the curve has no visible length")
    total = sum(r.s[-1] for r in runs)
    diag = np.hypot(ax.bbox.width, ax.bbox.height)

    # preferred spot, as (run index, arclength)
    target = None
    if at_x is not None:
        tx = ax.transData.transform((at_x, np.nanmean(y)))[0]
        best = min(((k, int(np.argmin(np.abs(r.P[:, 0] - tx)))) for k, r in enumerate(runs)),
                   key=lambda ki: abs(runs[ki[0]].P[ki[1], 0] - tx))
        target = (best[0], runs[best[0]].s[best[1]])
    elif at_fraction is not None:
        want, acc = float(np.clip(at_fraction, 0, 1)) * total, 0.0
        for k, r in enumerate(runs):
            if want <= acc + r.s[-1] or k == len(runs) - 1:
                target = (k, min(want - acc, r.s[-1]))
                break
            acc += r.s[-1]
    target_xy = _interp(runs[target[0]], np.array([target[1]]), runs[target[0]].P)[0] if target else None

    obs_pts, obs_rad, obs_kind = _obstacles(ax, avoid, line, x, y, (), px)
    # under a halo the text may cross other lines; markers and texts stay hard
    hard_obs = obs_kind != LINE if knockout == "halo" else np.ones(len(obs_pts), dtype=bool)
    own_pts = np.concatenate([r.P[::2] for r in runs])
    own_s = np.concatenate([r.s[::2] for r in runs])
    own_run = np.concatenate([np.full(len(r.P[::2]), k) for k, r in enumerate(runs)])
    own_r = 0.5 * (line.get_linewidth() if line is not None else mpl.rcParams["lines.linewidth"]) * px

    ab = ax.bbox
    lo = np.array([ab.x0 + edge, ab.y0 + edge])
    hi = np.array([ab.x1 - edge, ab.y1 - edge])

    def evaluate(C, U, widths_k, angle_deg, extra_terms, own_skip, label_anchor, side_rank, bent):
        """Hard constraints and cost of one candidate, given its piece boxes."""
        a = 0.5 * widths_k
        b = np.full(len(C), 0.5 * H)
        viol = []
        corners = _corners(C, U, a, b)
        if np.any(corners < lo) or np.any(corners > hi):
            viol.append("outside")
        if abs(angle_deg) > max_angle + 1e-9:
            viol.append("angle")
        # only obstacles near this candidate can touch it or count for clearance
        mid = C.mean(axis=0)
        reach = (np.max(np.hypot(*(C - mid).T)) + np.hypot(a.max(), b.max()) + 4 * clear
                 + (obs_rad.max() if len(obs_rad) else 0.0))
        near = np.sum((obs_pts - mid) ** 2, axis=1) < reach ** 2
        depth = 0.0
        d_obs = _box_distance(C, U, a + clear, b + clear, obs_pts[near & hard_obs], obs_rad[near & hard_obs])
        if np.any(d_obs < 0):
            viol.append("overlap")
            # how deep, so that the least bad of the infeasible ones is the shallowest
            depth = _penetration(C, U, a + clear, b + clear, obs_pts[near & hard_obs],
                                 obs_rad[near & hard_obs]) / H
        if knockout == "halo" and np.any(near & ~hard_obs):
            d_soft = _box_distance(C, U, a, b, obs_pts[near & ~hard_obs], obs_rad[near & ~hard_obs])
            d_obs = np.minimum(d_obs, np.maximum(d_soft, 0.0))
        keep = ~own_skip & (np.sum((own_pts - mid) ** 2, axis=1) < reach ** 2)
        d_own = _box_distance(C, U, a + 0.5 * pad, b + 0.5 * pad, own_pts[keep], np.full(keep.sum(), own_r))
        if np.any(d_own < 0):
            viol.append("own curve")
        # which curve does the reader take this label for: the nearest one
        own_gap = 0.0 if own_skip.any() else float(np.min(_box_distance(
            C, U, a, b, own_pts[keep], np.full(keep.sum(), own_r)), initial=np.inf))
        lines_near = near & (obs_kind == LINE)
        other_gap = float(np.min(_box_distance(C, U, a, b, obs_pts[lines_near], obs_rad[lines_near]),
                                 initial=np.inf)) if lines_near.any() else np.inf
        terms = dict(extra_terms)
        terms["angle"] = abs(angle_deg) / 90.0
        nearest = float(np.min(d_obs))
        terms["clearance"] = max(0.0, 1.0 - nearest / (3 * clear)) if np.isfinite(nearest) else 0.0
        if target_xy is not None and label_anchor is not None:
            terms["target"] = float(np.hypot(*(label_anchor - target_xy))) / diag
        terms["side"] = float(side_rank)
        if other_gap < 0:
            terms["ambiguity"] = 2.0  # another line runs through the label (only possible under a halo)
        elif np.isfinite(other_gap):
            terms["ambiguity"] = float(np.clip(1.0 - (other_gap - own_gap) / H, 0.0, 1.0))
        if bent:
            terms["bent"] = 1.0
        cost = sum(w.get(k, 1.0) * v for k, v in terms.items()) + _HARD * len(viol) + 10.0 * depth
        return cost, {k: w.get(k, 1.0) * v for k, v in terms.items()}, tuple(viol)

    best = None
    considered = []
    offset_curves: dict = {}
    normals = [np.column_stack([-r.T[:, 1], r.T[:, 0]]) for r in runs]

    def consider(cand):
        nonlocal best
        cost, terms, viol, start = cand[0], cand[1], cand[2], cand[3]
        considered.append((start, cand[4], cand[5], cost, not viol))
        if best is None or cost < best[0]:
            best = cand

    for rank, sd in enumerate(sides):
        if sd in ("start", "end"):
            for k, r in enumerate(runs):
                i = -1 if sd == "end" else 0
                E = r.P[i]
                o = r.T[i] * (1 if sd == "end" else -1)
                u, _ = _rightwards(o) if rotate else (np.array([1.0, 0.0]), False)
                half = abs(o @ u) * 0.5 * W + abs(o @ np.array([-u[1], u[0]])) * 0.5 * H
                C0 = E + o * (pad + half)
                Cp = C0[None] + np.outer(centres - 0.5 * W, u)
                Up = np.tile(u, (len(Cp), 1))
                ang = float(np.degrees(np.arctan2(u[1], u[0])))
                skip = (own_run == k) & (np.abs(own_s - r.s[i]) < 0.5 * own_r + step)
                anchor = E if target_xy is not None else None
                cost, terms, viol = evaluate(Cp, Up, widths, ang, {}, skip, anchor, rank, False)
                consider((cost, terms, viol, r.s[i], sd, False, Cp, Up, ang, k))
            continue

        for bent in forms:
            if sd == "on":
                shift = 0.0
            elif offset is not None:
                shift = offset * px
            else:
                shift = None  # rigid: from the curve's extent; bent: half height plus pad
            for k, r in enumerate(runs):
                if bent:
                    sh = shift if shift is not None else (0.5 * H + pad) * (1 if sd != "below" else -1)
                    # the text runs along the offset curve, so its length is measured there
                    n_fwd = np.column_stack([-r.T[:, 1], r.T[:, 0]])
                    Q_up = r.P + n_fwd * sh
                    Q_dn = r.P - n_fwd * sh
                    sq_up = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(Q_up, axis=0).T))])
                    sq_dn = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(Q_dn, axis=0).T))])
                    length = min(sq_up[-1], sq_dn[-1])
                else:
                    length = r.s[-1]
                too_long = length < W
                if too_long and bent:
                    continue

                if too_long:
                    starts = np.array([0.5 * (r.s[-1] - W)])
                elif slide or target is None or target[0] != k:
                    if not slide and target is not None:
                        continue
                    n_steps = max(2, int((length - W) / max(step, 0.15 * H)) + 1)
                    starts = np.linspace(0.0, r.s[-1] - W if not bent else r.s[-1] - W, n_steps) if r.s[-1] > W else np.array([0.0])
                else:
                    # pinned: the start that puts the aligned part of the label on the spot; which
                    # one that is depends on the reading direction, so both are tried and the
                    # loop below keeps the one whose anchor lands on the spot
                    st = target[1]
                    starts = np.array([st - 0.5 * W] if align == "center" else [st, st - W])
                    starts = np.clip(starts, 0.0, max(0.0, r.s[-1] - W))

                for s0 in starts:
                    i0 = int(np.searchsorted(r.s, max(s0, 0.0)))
                    i1 = min(int(np.searchsorted(r.s, s0 + W)), len(r.s) - 1)
                    if i1 - i0 < 2:
                        continue
                    chord = r.P[i1] - r.P[i0]
                    _, reversed_ = _rightwards(chord)
                    # reading start/end on the curve, for align and the target cost
                    a_s = {"center": s0 + 0.5 * W,
                           "left": s0 + (W if reversed_ else 0.0),
                           "right": s0 + (0.0 if reversed_ else W)}[align]
                    if not slide and target is not None and align != "center" and abs(a_s - target[1]) > 0.25 * W:
                        continue  # the other reading direction's start
                    anchor = _interp(r, np.array([a_s]), r.P)[0]
                    skip = np.zeros(len(own_pts), dtype=bool)

                    if not bent:
                        pts = r.P[i0:i1 + 1]
                        c = pts.mean(axis=0)
                        if rotate:
                            _, _, vt = np.linalg.svd(pts - c, full_matrices=False)
                            u, _ = _rightwards(vt[0])
                        else:
                            u = np.array([1.0, 0.0])
                        n = np.array([-u[1], u[0]])
                        # the stretch of curve under the text is what lies within its
                        # length along u, which for horizontal text on a slope is less
                        # than the arclength window
                        under = np.abs((r.P - c) @ u) <= 0.5 * W + pad
                        j0 = i0 - int(np.argmin(under[i0::-1])) + 1 if not under[:i0 + 1].all() else 0
                        j1 = i1 + int(np.argmin(under[i1:])) - 1 if not under[i1:].all() else len(r.s) - 1
                        j0, j1 = min(j0, i0), max(j1, i1)
                        dn = (r.P[j0:j1 + 1] - c) @ n
                        extra = {}
                        if sd == "on":
                            sh = 0.0
                            extra["deviation"] = float(np.max(np.abs(dn))) / H
                            skip = (own_run == k) & (own_s >= r.s[j0] - pad) & (own_s <= r.s[j1] + pad)
                        elif shift is not None:
                            sh = shift
                        elif sd == "above":
                            sh = dn.max() + 0.5 * H + pad
                        else:
                            sh = dn.min() - 0.5 * H - pad
                        C0 = c + n * sh
                        Cp = C0[None] + np.outer(centres - 0.5 * W, u)
                        Up = np.tile(u, (len(Cp), 1))
                        ang = float(np.degrees(np.arctan2(u[1], u[0])))
                        cost, terms, viol = evaluate(Cp, Up, widths, ang, extra, skip, anchor, rank, False)
                        if too_long:
                            viol = viol + ("longer than the curve",)
                            cost += _HARD
                        if sd == "on" and extra["deviation"] > max_deviation:
                            viol = viol + ("deviation",)
                            cost += _HARD
                        consider((cost, terms, viol, s0, sd, False, Cp, Up, ang, k))
                    else:
                        sign = -1.0 if reversed_ else 1.0
                        n_fwd = normals[k]
                        # forward-frame shift: "above" in reading frame is the reading left normal
                        sh_read = sh
                        sh_fwd = sh_read * sign
                        key = (k, round(sh_fwd, 6))
                        if key not in offset_curves:
                            Q_ = r.P + n_fwd * sh_fwd
                            offset_curves[key] = (Q_, np.concatenate(
                                [[0.0], np.cumsum(np.hypot(*np.diff(Q_, axis=0).T))]))
                        Q, sq = offset_curves[key]
                        q0 = np.interp(s0, r.s, sq)
                        q1 = q0 + W
                        if q1 > sq[-1]:
                            continue
                        along = (q0 + centres) if not reversed_ else (q1 - centres)
                        s_k = np.interp(along, sq, r.s)
                        Cp = _interp(r, s_k, Q)
                        Up = _interp(r, s_k, r.T) * sign
                        Up /= np.maximum(np.hypot(*Up.T), 1e-12)[:, None]
                        ang_k = np.degrees(np.arctan2(Up[:, 1], Up[:, 0]))
                        sw = (r.s >= s0) & (r.s <= np.interp(q1, sq, r.s))
                        kap = r.kappa[sw]
                        extra = {}
                        theta = np.unwrap(np.arctan2(r.T[sw, 1], r.T[sw, 0]))
                        extra["turning"] = float(np.sum(np.abs(np.diff(theta)))) if len(theta) > 1 else 0.0
                        dead = 1.0 / (20 * H)
                        sg = np.sign(np.where(np.abs(kap) > dead, kap, 0))
                        sg = sg[sg != 0]
                        extra["inflection"] = float(np.count_nonzero(np.diff(sg))) if len(sg) > 1 else 0.0
                        ang = float(np.degrees(np.arctan2(*Up.mean(axis=0)[::-1])))
                        if sd == "on":
                            skip = (own_run == k) & (own_s >= s0 - pad) & (own_s <= np.interp(q1, sq, r.s) + pad)
                        cost, terms, viol = evaluate(Cp, Up, widths, float(np.max(np.abs(ang_k))), extra,
                                                     skip, anchor, rank, True)
                        rmin = 1.0 / max(float(np.max(np.abs(kap))) if len(kap) else 0.0, 1e-12)
                        if rmin < min_radius * H or np.any(1 - kap * sh_fwd < 0.3):
                            viol = viol + ("radius",)
                            cost += _HARD
                        consider((cost, terms, viol, s0, sd, True, Cp, Up, ang_k, k))

    if best is None:
        raise ValueError("the curve is shorter on screen than the label; nothing to place")

    cost, terms, viol, _, sd, bent, Cp, Up, ang, _ = best
    if viol:
        warnings.warn(f"curve label {text!r}: no allowed place is free, drew the least bad one "
                      f"(breaks: {', '.join(viol)})", stacklevel=2)

    # draw
    pe = list(text_kwargs.pop("path_effects", None) or [])
    if knockout == "halo":
        # the halo is the background showing through; a transparent axes falls back to the figure, then white
        ground = next((c for c in (ax.get_facecolor(), fig.get_facecolor()) if mpl.colors.to_rgba(c)[3] > 0),
                      "white")
        pe = [patheffects.withStroke(linewidth=2 * gap_pad, foreground=ground)] + pe
    kw = dict(ha="center", va="baseline", rotation_mode="anchor", **props)
    if pe:
        kw["path_effects"] = pe
    inv = ax.transData.inverted()
    texts = []
    if not bent:
        u = Up[0]
        n = np.array([-u[1], u[0]])
        centre = Cp.mean(axis=0) if len(pieces) == 1 else Cp[0] - u * (centres[0] - 0.5 * W)
        anchor = centre + n * base_off
        texts.append(ax.text(*inv.transform(anchor), text, rotation=ang, **kw))
    else:
        N = np.column_stack([-Up[:, 1], Up[:, 0]])
        for p, c, nn, a_ in zip(pieces, Cp, N, ang):
            texts.append(ax.text(*inv.transform(c + nn * base_off), p, rotation=float(a_), **kw))
    for t in texts:
        t.set_gid("curve-label")

    saved = None
    if knockout == "gap" and line is not None and sd == "on":
        saved = (np.array(line.get_xdata(), dtype=float), np.array(line.get_ydata(), dtype=float))
        Dl = line.get_transform().transform(np.column_stack(saved))
        dense = _densify(Dl, 1.0)
        a = 0.5 * widths + pad
        b = np.full(len(Cp), 0.5 * H + pad)
        # widen the boxes to touch each other, so a bent label leaves one gap, not one per glyph
        if bent and len(Cp) > 1:
            a = a + 0.5 * np.max(np.hypot(*np.diff(Cp, axis=0).T))
        Nn = np.column_stack([-Up[:, 1], Up[:, 0]])
        rel = dense[None] - Cp[:, None]
        inside = ((np.abs(np.einsum("mkj,mj->mk", rel, Up)) <= a[:, None])
                  & (np.abs(np.einsum("mkj,mj->mk", rel, Nn)) <= b[:, None])).any(axis=0)
        data = line.get_transform().inverted().transform(dense)
        data[inside] = np.nan
        line.set_data(data[:, 0], data[:, 1])

    boxes = [(c, u, 0.5 * wk, 0.5 * H) for c, u, wk in zip(Cp, Up, widths)]
    return CurveLabel(texts=texts, side=sd, bent=bent,
                      angle=float(np.mean(ang)) if np.ndim(ang) else float(ang),
                      cost=float(cost), terms=terms, violations=viol, boxes=boxes,
                      considered=considered, _line=line if saved is not None else None,
                      _line_data=saved)


def label_lines(
    ax: plt.Axes,
    lines: Sequence[Line2D] | None = None,
    labels: Sequence[str] | None = None,
    *,
    exhaustive: int = 4,
    sweeps: int = 1,
    **kwargs,
) -> list[CurveLabel]:
    """
    Label several lines on their curves, each placed around the others.

    Labels are placed one at a time and each placed label is an obstacle for
    the next, so the order matters. The line with the fewest free places goes
    Up to `exhaustive` lines, every order is tried and the one with the
    lowest total cost kept, which is cheap for the two to four curves of a
    typical panel. Beyond that the line with the fewest free places goes first
    (a dry run counts them), the usual greedy rule for map labels: the hard
    cases choose while there is still room. Then every label is placed again
    with all the others fixed (`sweeps` rounds), since greedy can let an early
    label take the only good spot of a later one.

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        Axes holding the lines, laid out and frozen.
    lines : sequence of Line2D, optional
        Lines to label. Default: every line in `ax` whose label does not start
        with an underscore.
    labels : sequence of str, optional
        Texts, one per line. Default: each line's own label.
    exhaustive : int, optional
        Largest number of lines for which every order is tried. Default 4.
    sweeps : int, optional
        Greedy only: rounds of re-placing each label with the others fixed.
        Default 1; 0 keeps the greedy result.
    **kwargs
        Forwarded to `draw_curve_label` for every line; ``color`` defaults to
        the line's colour.

    Returns
    -------
    list of CurveLabel
        In the order of `lines`.
    """
    if lines is None:
        lines = [l for l in ax.lines if not str(l.get_label()).startswith("_")]
    lines = list(lines)
    labels = list(labels) if labels is not None else [str(l.get_label()) for l in lines]
    if len(labels) != len(lines):
        raise ValueError("one label per line")

    def run(line, label, dry):
        kw = {"color": line.get_color(), **kwargs}
        # a line need not be in data coordinates (axhline is not), so go through display
        xy = (line.get_transform() - ax.transData).transform(np.asarray(line.get_xydata(), dtype=float))
        with warnings.catch_warnings():
            if dry:
                warnings.simplefilter("ignore")
            lab = draw_curve_label(ax, xy[:, 0], xy[:, 1], label, line=line, **kw)
        if dry:
            free = sum(1 for c in lab.considered if c[4])
            lab.remove()
            return free
        return lab

    def place_in(order) -> dict[int, CurveLabel]:
        out = {}
        for i in order:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                out[i] = run(lines[i], labels[i], False)
        return out

    def clear(labs) -> None:
        for lab in labs.values():
            lab.remove()

    def total(labs) -> float:
        return sum(lab.cost for lab in labs.values())

    if len(lines) <= exhaustive:
        # few enough to try every order and keep the cheapest
        best_order, best_cost = None, np.inf
        for order in itertools.permutations(range(len(lines))):
            trial = place_in(order)
            cost = total(trial)
            clear(trial)
            if cost < best_cost - 1e-9:
                best_order, best_cost = order, cost
        placed = place_in(best_order)
    else:
        placed: dict[int, CurveLabel] = {}
        todo = list(range(len(lines)))
        while todo:
            room = {i: run(lines[i], labels[i], True) for i in todo}
            i = min(todo, key=lambda k: room[k])
            placed.update(place_in([i]))
            todo.remove(i)
        for _ in range(max(0, sweeps)):
            changed = False
            for i in range(len(lines)):
                old = placed[i]
                before = (old.side, old.bent, [t.get_position() for t in old.texts])
                old.remove()
                placed.update(place_in([i]))
                new = placed[i]
                changed |= (new.side, new.bent, [t.get_position() for t in new.texts]) != before
            if not changed:
                break

    for lab in placed.values():
        if lab.violations:
            warnings.warn(f"curve label {lab.text.get_text()!r}: no allowed place is free, drew the "
                          f"least bad one (breaks: {', '.join(lab.violations)})", stacklevel=2)
    return [placed[i] for i in range(len(lines))]
