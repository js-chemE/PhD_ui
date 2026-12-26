from phd_ui.plotting.core import update_params, update_params_string, PARAMS, FIGSIZE, set_locators, add_reciprocal_axis, add_inverse_temperature_axis, freeze_layout, legend_above
from phd_ui.plotting.conversion import INCH2CM, inches_to_cm, cm_to_inches
from phd_ui.plotting.export import save_figure
from phd_ui.plotting.journal_check import check_journal_rules
from phd_ui.plotting.figsize import (
    get_figsizes,
    get_figsize,
    get_journals,
    get_journal,
    get_journal_rules,
    set_journal,
    FigsizeKeyError,
    SLIDE_CANVAS,
    SLIDE_BODY,
)
from phd_ui.plotting.draw import draw_peak, draw_vscale, draw_colorbar
from phd_ui.plotting.curve_label import CurveLabel, draw_curve_label, label_lines
from phd_ui.plotting.grid import panel_grid, panel_mosaic
from phd_ui.plotting.molecule import draw_atom, draw_bond, draw_molecule, draw_projection, save_spin_gif
from phd_ui.plotting.matrix import Block, Equation, Stripe, Term, draw_matrix, draw_matrix_equation
from phd_ui.plotting.params import BASE_PARAMS, SLIDE_FRAME_SCALE, SLIDE_LINE_SCALE, SLIDE_SCALE, frame_scale_for_key, get_params, line_scale_for_key, scale_for_key
from phd_ui.plotting.layout import check_layout, component, nice_ticks, panel_label, slide_ticks


__all__ = [
    "update_params",
    "update_params_string",
    "get_params",
    "scale_for_key",
    "line_scale_for_key",
    "frame_scale_for_key",
    "SLIDE_FRAME_SCALE",
    "check_layout",
    "nice_ticks",
    "panel_label",
    "component",
    "slide_ticks",
    "SLIDE_LINE_SCALE",
    "BASE_PARAMS",
    "SLIDE_SCALE",
    "PARAMS",
    "FIGSIZE",
    "INCH2CM",
    "inches_to_cm",
    "cm_to_inches",
    "save_figure",
    "set_locators",
    "freeze_layout",
    "legend_above",
    "add_reciprocal_axis",
    "add_inverse_temperature_axis",
    "get_figsizes",
    "get_figsize",
    "get_journals",
    "get_journal",
    "get_journal_rules",
    "check_journal_rules",
    "set_journal",
    "FigsizeKeyError",
    "SLIDE_CANVAS",
    "SLIDE_BODY",
    "draw_peak",
    "draw_vscale",
    "draw_colorbar",
    "draw_curve_label",
    "label_lines",
    "CurveLabel",
    "panel_grid",
    "panel_mosaic",
    "draw_atom",
    "draw_bond",
    "draw_molecule",
    "draw_projection",
    "save_spin_gif",
    "Block",
    "Equation",
    "Stripe",
    "Term",
    "draw_matrix",
    "draw_matrix_equation",
]
