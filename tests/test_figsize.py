import pytest

from phd_ui.plotting.conversion import INCH2CM
from phd_ui.plotting.figsize import (
    SLIDE_BODY,
    SLIDE_CANVAS,
    FigsizeKeyError,
    get_figsize,
    get_figsizes,
)
from phd_ui.plotting.params import SLIDE_SCALE, scale_for_key


def test_default_is_inches():
    """The table is stored in cm, but matplotlib wants inches, so inches is
    the default -- getting this backwards silently produces a figure 2.54x
    too large in each dimension."""
    cm = get_figsize("double", in_metric=True)
    inches = get_figsize("double")
    assert cm == (18, 11.5)
    assert inches == pytest.approx((18 / INCH2CM, 11.5 / INCH2CM))
    assert get_figsize("double", in_metric=False) == inches


def test_get_figsizes_default_matches_get_figsize():
    table = get_figsizes()
    assert table["double"] == get_figsize("double")
    assert get_figsizes(in_metric=True)["double"] == (18, 11.5)


def test_every_key_is_a_positive_pair():
    for key, value in get_figsizes(in_metric=True).items():
        assert len(value) == 2, key
        assert all(v > 0 for v in value), key


def test_unknown_key_raises_and_lists_the_alternatives():
    """An unknown key used to warn and fall back to matplotlib's default size,
    so a typo silently produced a wrongly-sized figure."""
    with pytest.raises(KeyError) as excinfo:
        get_figsize("definitely_not_a_key")
    message = str(excinfo.value)
    assert "definitely_not_a_key" in message
    for key in get_figsizes():
        assert key in message


def test_renamed_key_names_its_replacement():
    with pytest.raises(FigsizeKeyError) as excinfo:
        get_figsize("double_single_height")
    assert "renamed to 'double_single'" in str(excinfo.value)


def test_error_is_catchable_as_keyerror_and_prints_multiline():
    """FigsizeKeyError subclasses KeyError so `except KeyError` still works,
    but overrides __str__ -- KeyError's default reprs its argument, which
    would collapse the key list onto one line full of literal \\n."""
    assert issubclass(FigsizeKeyError, KeyError)
    with pytest.raises(KeyError) as excinfo:
        get_figsize("nope")
    assert "\n" in str(excinfo.value)
    assert "\\n" not in str(excinfo.value)


def test_widths_are_grouped_by_target_column():
    table = get_figsizes(in_metric=True)
    assert {w for k, (w, _) in table.items() if k.startswith("single")} == {9}
    assert {w for k, (w, _) in table.items() if k.startswith("double")} == {18}


def test_slide_keys_fit_the_slide_body_box():
    """Every slide preset except the full-bleed one is cut from the body box,
    the area left under the title band. A key that overflowed it would be
    silently shrunk on import, which is the whole thing the table prevents."""
    table = get_figsizes(in_metric=True)
    body_width, body_height = SLIDE_BODY
    for key, (width, height) in table.items():
        if not key.startswith("slide") or key == "slide_full_16x9":
            continue
        assert width <= body_width, key
        assert height <= body_height, key


def test_slide_full_bleed_is_the_whole_canvas():
    assert get_figsize("slide_full_16x9", in_metric=True) == SLIDE_CANVAS


def test_slide_widths_are_the_body_box_and_its_half():
    """Half of the body width lands on the body height, so a half-width slide
    figure and a square one share a width and `slide_square` is square."""
    table = get_figsizes(in_metric=True)
    body_width, body_height = SLIDE_BODY
    widths = {
        w for k, (w, _) in table.items()
        if k.startswith("slide") and k not in ("slide_full_16x9", "slide_third", "slide_two_thirds", "slide_two_thirds_short")
    }
    assert widths == {body_width, body_height}
    # one of three side by side: the body width less two 1 cm gaps, in thirds
    assert get_figsize("slide_third", in_metric=True)[0] == pytest.approx((body_width - 2) / 3, abs=0.2)
    # two of three: two thirds plus the gap between them, text in the remaining third
    assert get_figsize("slide_two_thirds", in_metric=True)[0] == pytest.approx(2 * (body_width - 2) / 3 + 1, abs=0.2)
    assert get_figsize("slide_two_thirds_short", in_metric=True) == (get_figsize("slide_two_thirds", in_metric=True)[0], body_height / 2)
    assert get_figsize("slide_square", in_metric=True) == (body_height, body_height)
    assert get_figsize("slide_full", in_metric=True) == SLIDE_BODY


def test_dropped_aspect_keys_name_their_replacement():
    """16:9 and 4:3 decks are the same height and differed only in usable
    width, so the aspect no longer appears in the names."""
    for old, new in [
        ("slide_16x9", "slide_full"),
        ("slide_4x3", "slide_full"),
        ("slide_tall", "slide_square"),
    ]:
        with pytest.raises(FigsizeKeyError) as excinfo:
            get_figsize(old)
        assert f"renamed to '{new}'" in str(excinfo.value)


def test_slide_keys_carry_the_talk_scale():
    """The point of a slide key is the 2x point size that comes with it, so
    every one of them must resolve to `SLIDE_SCALE`, the new names included."""
    for key in get_figsizes():
        expected = SLIDE_SCALE if key.startswith("slide") else 1.0
        assert scale_for_key(key) == expected, key


# --- journal column widths -------------------------------------------------

from phd_ui.plotting.figsize import RIM_CM, get_journal, get_journal_rules, get_journals, set_journal

# Limits from the I&EC Research author guide (ACS): single column up to 240 pt,
# double column 300 to 504 pt, depth at most 660 pt including the caption.
ACS_SINGLE_MAX_CM = 240 / 72 * INCH2CM
ACS_DOUBLE_CM = (300 / 72 * INCH2CM, 504 / 72 * INCH2CM)
ACS_DEPTH_MAX_CM = 660 / 72 * INCH2CM


@pytest.fixture
def reset_journal():
    """Put the module-level journal back, so one test cannot leak into the next."""
    yield
    set_journal("default")


def test_default_journal_keeps_the_stored_table():
    assert get_journal() == "default"
    assert get_figsize("single", in_metric=True) == (9, 6.5)
    assert get_figsize("double", in_metric=True, journal="default") == (18, 11.5)


def test_journal_keeps_the_shape_of_document_keys():
    """The height follows the width, so a key keeps its aspect ratio; slide
    keys are left alone."""
    for key, (w, h) in get_figsizes(in_metric=True).items():
        w_acs, h_acs = get_figsize(key, in_metric=True, journal="acs")
        if key.startswith("slide"):
            assert (w_acs, h_acs) == (w, h), key
        else:
            assert h_acs / w_acs == pytest.approx(h / w), key


def test_height_cm_overrides_the_scaled_height():
    assert get_figsize("single", in_metric=True, journal="acs", height_cm=6.5)[1] == 6.5
    assert get_figsize("single", journal="acs", height_cm=6.5)[1] == pytest.approx(6.5 / INCH2CM)


def test_single_double_keys_take_the_single_width():
    widths = get_journals()["acs"]["widths_cm"]
    assert get_figsize("single_double", in_metric=True, journal="acs")[0] == pytest.approx(widths["single"] - 2 * RIM_CM)
    assert get_figsize("double_single", in_metric=True, journal="acs")[0] == pytest.approx(widths["double"] - 2 * RIM_CM)


def test_acs_keys_fit_the_journal_limits():
    for key, (w, h) in get_figsizes(in_metric=True, journal="acs").items():
        if key.startswith("single"):
            assert w <= ACS_SINGLE_MAX_CM, key
        elif key.startswith("double"):
            assert ACS_DOUBLE_CM[0] <= w <= ACS_DOUBLE_CM[1], key
        else:
            continue
        # the *_long keys (24 cm) are taller than an ACS page allows; they are
        # for theses and SI pages, not for a figure in the article itself
        if not key.endswith("_long"):
            assert h <= ACS_DEPTH_MAX_CM, key


def test_set_journal_is_used_when_none_is_passed(reset_journal):
    set_journal("acs")
    assert get_journal() == "acs"
    assert get_figsize("single", in_metric=True)[0] == pytest.approx(get_journals()["acs"]["widths_cm"]["single"] - 2 * RIM_CM)


def test_unknown_journal_raises_and_lists_the_known_ones(reset_journal):
    with pytest.raises(KeyError) as excinfo:
        get_figsize("single", journal="nature")
    assert "acs" in str(excinfo.value)
    with pytest.raises(KeyError):
        set_journal("nature")
    assert get_journal() == "default"


def test_acs_rules_match_the_author_guide():
    """journals.json is typed by hand from the guide; the guide gives points,
    the file cm, so check the conversion once."""
    rules = get_journal_rules("acs")
    limits = rules["limits"]
    assert rules["widths_cm"]["single"] <= ACS_SINGLE_MAX_CM
    assert rules["widths_cm"]["double"] == pytest.approx(ACS_DOUBLE_CM[1], abs=0.01)
    assert limits["double_min_width_cm"] == pytest.approx(ACS_DOUBLE_CM[0], abs=0.01)
    assert limits["max_depth_cm"] == pytest.approx(ACS_DEPTH_MAX_CM, abs=0.01)
    assert limits["caption_line_cm"] == pytest.approx(12 / 72 * INCH2CM, abs=0.01)
    assert (limits["min_font_pt"], limits["min_line_pt"]) == (4.5, 0.5)
    assert rules["dpi"] == {"line_art": 1200, "greyscale": 600, "colour": 300, "cover": 300}
    assert "source" in rules


def test_journal_sizes_are_added_only_for_that_journal(reset_journal):
    rim = 2 * RIM_CM
    assert get_figsize("toc", in_metric=True, journal="acs") == pytest.approx((8.46 - rim, 4.72 - rim))
    assert get_figsize("cover", in_metric=True, journal="acs") == pytest.approx((17.19 - rim, 13.82 - rim))
    with pytest.raises(KeyError):
        get_figsize("toc")
    set_journal("acs")
    assert get_figsize("toc", in_metric=True) == pytest.approx((8.46 - 2 * RIM_CM, 4.72 - 2 * RIM_CM))


def test_get_journal_rules_follows_set_journal(reset_journal):
    assert get_journal_rules() == get_journals()["default"]
    set_journal("acs")
    assert get_journal_rules() == get_journals()["acs"]


def test_saved_acs_figure_is_the_journal_width(tmp_path, reset_journal):
    """The file save_figure writes, rim included, is the journal's column width."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from phd_ui.plotting import core
    from phd_ui.plotting.export import save_figure

    set_journal("acs")
    core.update_params_string("single")
    fig, ax = plt.subplots(figsize=get_figsize("single"))
    ax.plot([0, 1], [0, 1])
    ax.set_xlabel("time / s")
    ax.set_ylabel("conversion / %")
    save_figure(fig, tmp_path, "width", as_pdf=False, check=False)
    plt.close(fig)
    from PIL import Image

    width_px = Image.open(tmp_path / "width.png").size[0]
    assert width_px / 300 * INCH2CM == pytest.approx(8.46, abs=0.05)
