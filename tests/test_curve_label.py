"""Placement rules of `draw_curve_label` and `label_lines` beyond the basics in test_plotting_axes."""

import warnings

import matplotlib.pyplot as plt
import numpy as np
import pytest

from phd_ui import plotting


def _axes(xlim=(0, 10), ylim=(-1.5, 1.5)):
    fig, ax = plt.subplots(figsize=(4, 3))
    ax.set(xlim=xlim, ylim=ylim)
    fig.canvas.draw()
    plotting.freeze_layout(fig)
    return fig, ax


def _inside(ax, label):
    box = ax.bbox
    for t in label.texts:
        e = t.get_window_extent()
        if e.x0 < box.x0 or e.x1 > box.x1 or e.y0 < box.y0 or e.y1 > box.y1:
            return False
    return True


def test_free_label_goes_to_the_flat_stretch():
    """A rigid label on the line must not sit where the curve bends under it."""
    fig, ax = _axes()
    x = np.linspace(0, 10, 400)
    y = np.where(x < 5, np.sin(3 * x), 0.5)
    (line,) = ax.plot(x, y)
    lab = plotting.draw_curve_label(ax, x, y, "flat part", line=line)
    assert not lab.violations
    assert ax.transData.inverted().transform(lab.boxes[0][0])[0] > 5.0
    plt.close(fig)


def test_label_avoids_another_line():
    fig, ax = _axes()
    x = np.linspace(0, 10, 300)
    (a,) = ax.plot(x, 0.1 * x - 0.5)
    (b,) = ax.plot(x, 0.1 * x - 0.45)   # nearly on top of a on the left half
    b.set_data(x[x > 5], (0.1 * x - 0.45)[x > 5] * 0 + 1.2)
    b.set_data(np.r_[x[x <= 5], x[x > 5]], np.r_[(0.1 * x - 0.45)[x <= 5], np.full((x > 5).sum(), 1.2)])
    lab = plotting.draw_curve_label(ax, x, 0.1 * x - 0.5, "a", line=a, side="above")
    assert not lab.violations
    plt.close(fig)


def test_bent_label_follows_a_tight_curve():
    fig, ax = _axes(xlim=(-1.2, 1.2), ylim=(-1.2, 1.2))
    t = np.linspace(0.1 * np.pi, 0.9 * np.pi, 400)
    (line,) = ax.plot(np.cos(t), np.sin(t))
    lab = plotting.draw_curve_label(ax, np.cos(t), np.sin(t), "along the arc", line=line, bend=True)
    assert lab.bent and len(lab.texts) > 5
    angles = [((t_.get_rotation() + 180) % 360) - 180 for t_ in lab.texts]
    assert max(angles) - min(angles) > 20, "glyphs should turn with the arc"
    assert all(abs(a) <= 90 for a in angles), "no glyph upside down"
    plt.close(fig)


def test_bend_auto_prefers_rigid_on_a_straight_line():
    fig, ax = _axes()
    x = np.linspace(0, 10, 200)
    lab = plotting.draw_curve_label(ax, x, 0.1 * x, "straight", bend="auto")
    assert not lab.bent
    plt.close(fig)


def test_no_rotation_keeps_text_horizontal():
    fig, ax = _axes()
    x = np.linspace(0, 10, 200)
    lab = plotting.draw_curve_label(ax, x, 0.2 * x - 1, "flat text", rotate=False, side="above")
    assert lab.text.get_rotation() == pytest.approx(0.0, abs=1e-6)
    plt.close(fig)


def test_end_label_sits_past_the_last_point():
    fig, ax = _axes(xlim=(0, 14))
    x = np.linspace(0, 10, 100)
    lab = plotting.draw_curve_label(ax, x, 0 * x, "end", side="end", rotate=False)
    assert lab.side == "end"
    assert lab.text.get_window_extent().x0 > ax.transData.transform((10, 0))[0]
    plt.close(fig)


def test_align_left_starts_the_label_at_the_spot():
    fig, ax = _axes()
    x = np.linspace(0, 10, 300)
    lab = plotting.draw_curve_label(ax, x, 0 * x, "left", at_x=3.0, align="left", side="above")
    x0 = lab.text.get_window_extent().x0
    assert x0 == pytest.approx(ax.transData.transform((3.0, 0))[0], abs=3.0)
    plt.close(fig)


def test_impossible_placement_warns_and_still_draws():
    fig, ax = _axes(xlim=(0, 1))
    x = np.linspace(0, 1, 50)
    with pytest.warns(UserWarning, match="least bad"):
        lab = plotting.draw_curve_label(ax, x, 0 * x, "a label far too long for this tiny axes box " * 2,
                                        rotate=False)
    assert lab.violations
    plt.close(fig)


def test_remove_restores_the_line():
    fig, ax = _axes()
    x = np.linspace(0, 10, 200)
    (line,) = ax.plot(x, 0 * x)
    lab = plotting.draw_curve_label(ax, x, 0 * x, "gap", line=line)
    assert np.isnan(line.get_xdata()).any()
    lab.remove()
    assert not np.isnan(line.get_xdata()).any() and len(line.get_xdata()) == 200
    plt.close(fig)


def test_label_lines_keeps_labels_apart_and_inside():
    fig, ax = _axes(ylim=(0, 1.2))
    x = np.linspace(0, 10, 300)
    for k in (0.08, 0.16, 0.32, 0.64):
        ax.plot(x, 1 - np.exp(-k * x), label=f"k = {k}")
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        labs = plotting.label_lines(ax, side="auto")
    assert all(not l.violations for l in labs)
    assert all(_inside(ax, l) for l in labs)
    boxes = [l.text.get_window_extent() for l in labs]
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            assert not boxes[i].overlaps(boxes[j])
    plt.close(fig)
