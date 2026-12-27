import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pytest

from phd_ui.plotting import core
from phd_ui.plotting.figsize import get_figsize, set_journal
from phd_ui.plotting.journal_check import check_journal_rules


@pytest.fixture
def acs():
    """Check against ACS, and put the journal back afterwards."""
    set_journal("acs")
    yield
    set_journal("default")


def _print_figure():
    # a plain print figure in the house style, at the ACS single-column size
    core.update_params_string("single")
    fig, ax = plt.subplots(figsize=get_figsize("single"))
    ax.plot([0, 1], [0, 1])
    ax.set_xlabel("time / s")
    ax.set_ylabel("conversion / %")
    return fig, ax


def test_default_journal_is_not_checked():
    fig, ax = _print_figure()
    ax.text(0.5, 0.5, "tiny", fontsize=2)
    assert check_journal_rules(fig) == []
    plt.close(fig)


def test_house_style_without_grid_meets_acs(acs):
    fig, _ = _print_figure()
    assert check_journal_rules(fig) == []
    plt.close(fig)


def test_small_text_is_reported(acs):
    fig, ax = _print_figure()
    ax.text(0.5, 0.5, "tiny", fontsize=4)
    problems = check_journal_rules(fig)
    assert any("text" in p and "4.5 pt" in p for p in problems)
    plt.close(fig)


def test_thin_lines_are_reported_by_kind(acs):
    fig, ax = _print_figure()
    ax.plot([0, 1], [1, 0], lw=0.3)
    ax.spines["left"].set_linewidth(0.2)
    problems = check_journal_rules(fig)
    assert any(p.startswith("1 data lines") for p in problems)
    assert any(p.startswith("1 spines") for p in problems)
    plt.close(fig)


def test_marker_only_lines_are_not_lines(acs):
    fig, ax = _print_figure()
    ax.plot([0, 1], [0.5, 0.5], ls="none", marker="o", lw=0.1)
    assert check_journal_rules(fig) == []
    plt.close(fig)


def test_save_figure_warns(acs, tmp_path):
    from phd_ui.plotting.export import save_figure

    fig, ax = _print_figure()
    ax.text(0.5, 0.5, "tiny", fontsize=3)
    with pytest.warns(UserWarning, match="below the acs minimum"):
        save_figure(fig, tmp_path, "check", as_pdf=False)
    plt.close(fig)


def test_journal_font_on_document_keys_only(acs):
    """ACS names Helvetica and Arial; where neither is installed a font with the same metrics stands in."""
    from phd_ui.plotting.figsize import METRIC_COMPATIBLE

    allowed = {"Helvetica", "Arial", *METRIC_COMPATIBLE.values()}
    core.update_params_string("single")
    assert plt.rcParams["font.sans-serif"][0] in allowed
    assert plt.rcParams["mathtext.rm"] == plt.rcParams["font.sans-serif"][0]
    assert tuple(plt.rcParams["figure.figsize"]) == pytest.approx(get_figsize("single"))
    core.update_params_string("slide")
    assert plt.rcParams["font.sans-serif"][0] == "Source Sans 3"


def test_default_journal_keeps_the_house_fonts():
    core.update_params_string("single")
    assert plt.rcParams["font.sans-serif"][0] == "Source Sans 3"
    assert plt.rcParams["mathtext.rm"] == "Source Serif 4"
