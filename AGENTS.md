# AGENTS.md

How `phd_ui` is built and tested, its code conventions, and the house rules for every figure made with it. The plotting rules here are the canonical copy that the sibling repos point to. Read this and [`DESIGN.md`](DESIGN.md) before changing anything.

Commits and pull requests go under the maintainer's name only: no co-author trailer, session link or "Generated with" line from a coding assistant.

## Commands

```bash
# Install in editable mode (uv is used in this project)
uv sync
# or: pip install -e .

# Run all tests
pytest

# Run a single test
pytest tests/test_colors.py::test_rgb_to_hex
```

## Conventions

- **Docstrings**: NumPy/SciPy style (summary line, then `Parameters`, `Returns`, `Raises`, `Notes` sections as applicable). Follow this convention for any docstring you write or edit.
- **Type hints**: everywhere. All function and method signatures (parameters and return types) and class attributes are fully typed.
- **Comments**: short and plain, saying what a block of code does, so students, colleagues and friends
  can follow it without knowing the project. One line above a block, not one on every line.

## Text & plot style conventions

Applies to code comments, docstrings, printed/repr output, and any figure text this library produces or that callers build with it (titles, axis labels, tick labels, legends, annotations). The same rule set lives in `me.md` in the Obsidian vault and in the sibling repos' `CLAUDE.md` files; keep them in sync if this changes. Any change to a style, plotting or typography rule also goes into the vault note `100 Notes/My PhD Style Guide.md` (the distributable style guide; update the affected section, the quick reference, *Still to do* and the change log).

- No em dashes ("—"). Use a comma, period, or separate sentence instead.
- Capitalize only in headers/titles, proper nouns, or where otherwise grammatically correct. Axis labels, tick labels, legend entries, and other in-plot text are lowercase by default.
- Axis labels use the format `quantity / unit` (the quantity divided by its unit), e.g. `time / s`, `temperature / K`. If the quantity is dimensionless, use an en dash "–" in place of the unit, e.g. `fraction / –`.
- Units and exponents use power notation, not slashes: `m^2 s^-1`, `mol m^-3 s^-1`, not `m^2/s`, `mol/m^3/s`. Applies in code, plots, printed output, and LaTeX math. In Obsidian notes, `\frac{}{}` fraction style is fine in math environments; code and plots still use the power form.
- Numbers and their units never break apart across a line, in any language and any medium: notes, LaTeX, Word, slides, web pages, mails (set 2026-12-15). The space between them is a non-breaking one: `~` or siunitx `\qty{240}{\celsius}` in LaTeX, `&nbsp;` (U+00A0) in HTML and Markdown, Ctrl+Shift+Space in Word. Same for ranges (`300–350 K`) and a sign with its number (`−5 K`).
- Equations (set 2026-12-15): a short one does not break at all (inline LaTeX: braces around it, `${E = mc^2}$`; HTML: a `white-space: nowrap` span). A long one breaks before the equals sign or another relation (`=`, `<`, `\approx`), and only where that is not possible before an operator (`+`, `−`, `\times`), so the new line starts with the relation or operator. In LaTeX that means display maths with `align` (`&= ...` and `&\quad + ...` at the line start); in Word, Equation Options, break on binary operators: Before.
- Sub- and superscripts are real ones wherever the medium can render them, for text as much as for digits (set 2026-12-15): $E_\mathrm{a}$, $S_\mathrm{MeOH}$, $a_\mathrm{BET}$, $\mathrm{m^2\,s^{-1}}$, $\ce{CO2}$, $\ce{Al^3+}$, never E_a, S_MeOH, m^2 or CO2 typed on the line. LaTeX and Obsidian: maths with `\mathrm` for text indices, or `\ce{}`; Word and PowerPoint: subscript and superscript formatting; HTML: `<sub>` and `<sup>` or the page's maths renderer; plots: mathtext. Unicode index characters (₂, ², ₐ) are no substitute: most letters do not exist and fonts draw them differently. On the line only where nothing renders: code identifiers, file names, frontmatter, commit messages, plain-text fields; there the code form (`E_a`, `m^2 s^-1`) stays, and in plain-text mail Unicode digits and signs (`CO₂`, `m²`) are the fallback.
- Subscripts identify, superscripts are for states (set 2026-10-26). Everything that says *which* one it is goes in the subscript: the role, the species, the method, the qualifier (`$a_\mathrm{BET}$`, `$V_\mathrm{p}$`, `$V_\mathrm{micro}$`, `$S_\mathrm{MeOH}$`, `$V_\mathrm{ads,N_2}$`), comma-separated when there are several. The superscript is reserved for the thermodynamic state or reference: `$p^\circ$` (standard or saturation pressure), `$V^\mathrm{STP}$`, `$n^\mathrm{a}$` (adsorbed). So a volume adsorbed at STP is `$V_\mathrm{ads,N_2}^\mathrm{STP}$`, never `$V_\mathrm{STP}$`. On a plot the state usually belongs in the caption instead, which keeps the axis short: write `N_2 adsorbed / cm^3 g^-1` and say "volumes at STP" in the caption rather than loading the label.
- Chemical species, formulas and reactions use the mhchem `\ce{}` package, always inside math: `$\ce{CO2}$`, `$\ce{Cu^0}$`, `$\ce{Al^3+}$`, `$\ce{CO2 + 3H2 <=> CH3OH + H2O}$`. Applies to Obsidian notes and LaTeX (thesis). Plain text stays only where math cannot render: file names/note titles, wikilinks, frontmatter, and code. Plot labels (set 2026-10-18): matplotlib has no mhchem, so a species standing as a name (legend entry, annotation) is written `$\mathsf{CO_2}$`, `$\mathsf{Al^{3+}}$`, `$\mathsf{CO_2 + 3H_2 \rightleftharpoons CH_3OH + H_2O}$`: `\mathsf` resolves to Source Sans 3, so the formula matches the words beside it. A species as the subscript of a quantity stays `\mathrm` (`$S_\mathrm{MeOH}$`, `$E_\mathrm{a}$`) to match the maths symbol it hangs on. Not `$\mathrm{CO_2}$` for a bare species: on print presets that comes out in Source Serif 4, a serif formula in sans text. Rendered comparison: `phd_ui/docs/style_comparison/formulas.png`.
- Fonts: two families, both open and bundled in `phd_ui`: Source Sans 3 and Source Serif 4. Source Sans 3 is used for all figure and slide text, with hierarchy by size and weight, never a second sans. Maths matches the body text it sits beside: Source Serif 4 in print figures and the thesis body, Source Sans 3 italic on slides. Words and units upright, quantities italic. Matplotlib uses mathtext, not usetex. Slides use Source Sans 3 (embedded in the pptx) instead of Segoe UI. Thesis: LuaLaTeX, Source Serif 4 body, Source Sans 3 headings and captions, unicode-math with Source Serif 4 letters over STIX Two Math symbols. Details, preamble and open to-dos: `phd_ui` AGENTS.md, section *Typography*.
- Citing a paper where the reference stands alone, on a slide or in a source line on a figure (set 2026-10-18; not for running text, where the document's own citation style applies, numbered or a short author-year form, and the bibliography follows that same style): `<first author> et al. (<group lead>), <journal abbreviation> <year>`, e.g. `Vico van Berkel et al. (Urakawa), J. Catal. 2024`. The bracket names the professor or well-known name behind the paper, usually the last author, and is dropped when the first author is that name (`Urakawa et al., J. Phys. Chem. C 2019`). Two authors: `Maeder & Zilian, Chemom. Intell. Lab. Syst. 1988`; one: `Noda, Appl. Spectrosc. 1993`. Journal abbreviations as Zotero gives them: ISO 4 as the standard has it, punctuation included (`Appl. Catal. B: Environ.`, `Angew. Chem. Int. Ed.`, `Analyst`), set 2026-11-08; the Zotero library was brought in line by `phd_execute.zotero`, see the vault note `000 AIOS/History/2026-11-08 1650 Journal Abbreviation Conventions and Zotero Cleanup`). `text.cite()` builds the string; in the vault it sits beside the Zotero wikilink, which stays `[[@Key.Title.Year]]`.

## Plotting conventions

**This is the canonical copy.** These rules govern every figure built on
`phd_ui`, in this repo and in every caller (`phd_execute` notebooks above all).
The sibling repos point here rather than restating them; when a rule changes,
it changes here. Examples are written as `plotting.<fn>`; callers that import
the package as `ui` read that as `ui.plotting.<fn>`.

### No panel titles, except on grids of rows and columns
Set 2026-12-08. An axes title (`ax.set_title`) belongs only on a figure whose
panels form rows and columns (small multiples, a condition per column). On any
other figure the panel carries no title: a fixed condition goes right next to
the panel label (`plotting.panel_label(ax, "(a) 8.5 nm pore")`), everything
else into the caption.

### Three questions before a plot: what, how, for what

Set 2026-10-26. Answer all three before writing the first line; they decide ticks, data, layout and size.

**1. What is plotted.**

| type | what it is | consequences |
|---|---|---|
| **conceptual / tutorial** | a concept explained *on* data, real or generated (mock data, with noise where that helps the point) | the data serve the explanation; few, conceptual ticks; annotations and reveal steps carry the story. Lives in `phd_execute/runs_tutorials/`, whose `CLAUDE.md` has the detailed rules |
| **scientific data** | results, ready to explain a finding | dense in information but one clear message; real ticks, units, uncertainties; every number traceable to the data |

**2. How it is built.** (revised 2026-10-26: keep notebooks simple)

| type | what it is | when |
|---|---|---|
| **normal figure** (default) | `plt.subplots` on a grid, one `build(key)` that runs unchanged for report and slide | almost always. Panels of a grid share a height per row and a width per column. Tag them with `plotting.panel_label(ax, "(a)")`, which sits inside the top-left corner (keep that corner free of data) |
| **components** | `plotting.component(key)`: one panel per file with a fixed axes box, saved canvas-exact, so every component of one key lines up | only when a slide needs pieces to move or reveal separately. Side by side: `single` (report), `slide_half` (two), `slide_third` (three) |

**Medium differences live in `phd_ui`, not in the notebook.** No `if key.startswith("slide")` branches for labels, limits or legends; if a figure only works with them, it is a sign the figure needs a different layout for both media, or components.

**3. For what.** **Slide** (`slide_*` keys, 2x type) or **report** (`single_*`, `double_*`). **Tutorials always get both**, plots through `render` and sketches too: a sketch is drawn once in its own units and saved as `<name>_report.svg` (18 cm or 9 cm wide, print type) and `<name>_slide.svg` (slide width, 2x type). A data plot gets the one it is for, both if it is going to both.

### Slide versus report, and the layout check

Set 2026-10-26. What the preset and `save_figure` do on their own:

| | report | slide |
|---|---|---|
| text, tick lengths, pads, marker sizes | 1x | 2x (`SLIDE_SCALE`) |
| data lines | 1x | 2.5x (`SLIDE_LINE_SCALE`; explicit `lw=` times `line_scale_for_key`) |
| frame: spines, tick widths, grid | 1x | 1x (`SLIDE_FRAME_SCALE`) |
| major ticks | as set | about three per linear, automatically ticked axis (`slide_ticks`, run by `save_figure`): 0, 4, 8 / 0, 0.5, 1.0 / 0, 400, 800. Fixed, symbolic and log ticks are left alone |

- **An axis starts and ends on a major tick** (0-800, not 0-760).
- **`save_figure` warns about layout problems** (`check_layout`): a text, arrow or legend leaving its axes; a text or legend on a data line (texts from `draw_curve_label` and texts given `set_gid("on-data")` are exempt); an axis label longer than its axis; labels of one panel running into another; a legend above the plot running into the panels; a grid whose rows or columns differ in size; an axis not ending on major ticks; a component label off its canvas; a figure title, or an axes title longer than a panel identifier (`TITLE_MAX_WORDS`, 6 words). A warning is a bug to fix, not noise.

### Reach for a helper before writing matplotlib by hand

If `phd_ui` has a function for it, use it. Sizing, saving, tick locators,
colours and colormaps, species colours: none of it gets reimplemented at the
call site. The ones that come up constantly:

| instead of | use |
|---|---|
| `figsize=(7.1, 3.5)` | `plotting.get_figsize("double_single")` |
| `fig.savefig(...)` twice for png + pdf | `plotting.save_figure(fig, dir_figures, name)` |
| `ax.xaxis.set_major_locator(MultipleLocator(...))` + `AutoMinorLocator` | `plotting.set_locators(ax, minor_x=…, minor_y=…, major_x=…, major_y=…)` |
| `"tab:blue"`, `"#1f77b4"`, `viridis`, `"0.3"` | `colors.BLUE.line` for a line, `colors.BLUE.dark` with `colors.BLUE.light` or white for a marker, `colors.BLUE.base` for a fill, `colors.SPECIES["MeOH"].color`, `colors.create_colormap_from_cmap(...)` |
| `ax.secondary_xaxis("top", functions=(lambda v: 1000/v - 273.15, …))` | `plotting.add_inverse_temperature_axis(ax, ticks=[…])`, or `add_reciprocal_axis` for the general case |
| `fig.set_layout_engine("none")`, `fig.tight_layout()` | `plotting.freeze_layout(fig)` |
| hand-drawn `Circle`s for atoms, CPK colours typed in | `plotting.draw_molecule(ax, atoms, bonds)`, colours from `colors.ATOMS` |
| a surface, particle or site sketch drawn as circles in matplotlib, or by hand from scratch | `sketch.Scene` + `sketch.slab` / `stack` / `vacancies` / `label`, a structured SVG (see `sketch/` under Architecture) |
| hand-rolled rotated text along a curve, or a legend for a few lines | `plotting.draw_curve_label(ax, x, y, text, line=…)` for one, `plotting.label_lines(ax)` for all lines of a panel; movements allowed by `slide`, `side`, `align`, `rotate`, `bend`, `knockout` |
| `fig.legend(..., bbox_to_anchor=(…, …))` for a legend that does not fit inside the axes | `plotting.legend_above(fig)` |
| small multiples whose panels must keep one physical size while the grid grows (`plt.subplots` shrinks them instead) | `plotting.panel_grid(nrows, ncols, panel_cm=3.5)`, with `merge=[(rows, cols)]` for a panel spanning several cells; or `plotting.panel_mosaic(layout)`. The width depends on content here, the one `get_figsize` exception |

Get the live inventory from the package (`dir(plotting)`, `dir(colors)`) rather
than from this table; the table is a reminder, not the list.

### Line tones for lines, fill tones for fills

Every scheme hue has four fill tones (`light`, `base`, `dark`, `darkest`)
and one line tone (`line`). **A plotted line takes `.line`; a
band, patch or drawn shape takes `.base` (or another fill tone). A marker has
a `.dark` edge and a white or `.light` fill of the same hue, whichever reads
better in the plot** (Julius, 2026-12-28; on a curve the edge may be `.line`).
The
fill tones were chosen on filled boxes in a drawing and are deliberately
mid-chroma, which is right there and wrong on a 1 pt stroke: a thin line
is perceived less saturated than the same colour as an area, so blue and
amber `base` fall to 2:1 against white and read as pastel. `.line` is the
same hue with the chroma lifted and the lightness pinned to the band line
palettes use, see *Line tones* in `colors/scheme.py` for the numbers.

`SCHEME_LINE` is the default `axes.prop_cycle` in every preset, so an
`ax.plot` without `color=` already comes out right. Species colours follow
the same split: `SPECIES[name].color` (and `SPECIES_COLORS`) for a trace,
`.fill` (`SPECIES_FILL_COLORS`) for a drawing. Red, pink and orange lie
within 41 degrees of hue, so two of them on one panel also need a line
style or a direct label; the inert greys separate by lightness only.

### Always size figures with `get_figsize`

**Never hardcode a `figsize` tuple.** Every figure takes its size from the
shared table:

```python
fig, ax = plt.subplots(figsize=plotting.get_figsize("double"))
```

- **It returns inches by default** (changed 2026-07; it used to default to cm
  and every call site had to pass `in_metric=False`). Pass `in_metric=True`
  only when you actually want the stored centimetres, e.g. to print a size or
  compare against a template.
- **Keys are named for the target column width**, not for a shape: `single_*`
  = 9 cm (one journal column), `double_*` = 18 cm (full width), `slide_*` for
  talks. On the document keys the suffix sets the height: `_short` 4.5, none
  6.5 (single) / 11.5 (double), `_square`, `_double`, `_long` 24 cm. The slide
  keys carry their own suffixes, see the next bullet. Get the live list with
  `get_figsizes()`; it is the authority, this list is a summary.
- **A journal sets the widths** (added 2026-12-26). The 9 / 18 cm of the
  document keys are the `default`; `get_figsize("single", journal="acs")` gives
  the journal's own column width (ACS: 8.46 / 17.78 cm, from the I&EC Research
  author guide), or `plotting.set_journal("acs")` once at the top of every
  notebook of that paper. The height scales with the width, so every key keeps
  its shape; `height_cm=` fixes a height where one is needed. The font scale
  stays, and slide keys are never touched. The widths live in
  `_assets/journals.json`: one entry per journal, with the source of its
  numbers. An entry holds more than widths: `sizes_cm` adds the journal's own
  keys (ACS: `toc` 8.46 × 4.72 cm, `cover`), and `limits`, `dpi`, `fonts` and
  `chemical_structures` hold the rest of its figure rules (minimum 4.5 pt text
  and 0.5 pt lines, maximum depth, contrast, resolution);
  `plotting.get_journal_rules("acs")` returns them. The ACS numbers are kept in
  step with `PhD_documents/_journals/IECR.md`.
- **`save_figure` checks the journal** (added 2026-12-26): with a journal set,
  it warns about text below the journal's minimum size and about data lines,
  spines, ticks or grid lines below its minimum width
  (`plotting.check_journal_rules(fig)` runs the same check by hand). The house
  grid (0.4 pt) is thinner than the ACS minimum of 0.5 pt. `double_long` stays taller than an ACS page (23.71 against
  23.28 cm including the caption): use it for the thesis or SI, not in the
  article.
- **Slide keys say how much of the slide the figure fills, not which deck it is
  for.** They are cut from the *body box*, 31 × 14.5 cm, which is a 16:9 canvas
  (`SLIDE_CANVAS`, 33.87 × 19.05) minus a 1.4 cm side margin, a 3.3 cm title
  band and a 1.25 cm bottom margin; `SLIDE_BODY` holds it and a test keeps the
  table inside it. Half that width plus a 2 cm gutter is 14.5 cm again, so the
  half-width and square keys share a width:

  | key | cm | for |
  |---|---|---|
  | `slide_short` | 31 × 6.5 | a band across the body, text under it |
  | `slide` | 31 × 10 | full width, room left for a takeaway line |
  | `slide_full` | 31 × 14.5 | the hero figure, everything under the title |
  | `slide_half` | 14.5 × 10 | one of two side by side |
  | `slide_square` | 14.5 × 14.5 | square at full body height, or beside bullets |
  | `slide_two_thirds` | 20.3 × 14.5 | two thirds of the body width at full height, text in the last third (added 2026-11-04) |
  | `slide_two_thirds_short` | 20.3 × 7.25 | the same width at half height, two stacked or one with text under it (added 2026-11-04) |
  | `slide_full_16x9` | 33.87 × 19.05 | true full bleed, no title. Rare |

  Aspect ratio is deliberately not in the names: 16:9 and 4:3 decks are the
  same height and differed only in usable width, and the reason to reach for a
  slide key is the 2x point size, not the shape of the deck. `slide_16x9` and
  `slide_4x3` now raise, pointing at `slide_full`; `slide_tall` at
  `slide_square`.
- **An unknown key raises** `FigsizeKeyError` (a `KeyError`), listing every
  available key and naming the replacement if one of the retired names was
  used (`double_single_height` → `double_single`, `double_small` →
  `double_short`, `fullpage` → `double_long`, plus the three slide keys
  above). It used to warn and fall back to matplotlib's default, so typos
  quietly produced wrongly-sized figures.
- For a grid whose height must scale with its content, **take the width from
  the table and compute only the height**, which keeps the column width right
  while letting the figure grow:
  ```python
  figsize=(plotting.get_figsize("double")[0], 1.45 * nrow)
  ```
  A figure whose *width* genuinely depends on content (an N×M parity grid, say)
  is the one legitimate exception; leave it computed and say so in a comment.

The point is that every figure destined for the same thesis, paper or talk
shares one width, so nothing gets rescaled on import and font sizes stay
consistent across figures.

### Font size comes from the preset, and slides get 2x

**Do not pass `fontsize=` at the call site.** `update_params_string(key)` sets
both the figure size and the point sizes that suit the medium, so pick the
preset and let it decide:

- **print keys** (`single_*`, `double_*`): 8 pt base, 9 pt axis labels, 8 pt
  ticks and legend. That is the publisher window (5-9 pt) and matches 10 pt
  body text at reading distance.
- **slide keys** (`slide_*`): **2x everything**, so 16 pt base, 18 pt labels,
  doubled tick lengths, pads and marker sizes, and **2.5x line widths**
  (`SLIDE_LINE_SCALE`, set 2026-10-26: data lines, axes, ticks, grid). 2x would
  keep lines at their print weight relative to the canvas, and projection and
  viewing distance thin lines out more than text. A hardcoded `lw=` is
  multiplied by `line_scale_for_key(key)`, a hardcoded `ms=` by
  `scale_for_key(key)`; sketches use `scene.lw()` for strokes and
  `scene.pt()` for text.

One point size cannot serve both media, and it should not. Absolute point size
is the right invariant *within* a medium, since every figure in a paper shares
a page and every figure in a talk shares a slide canvas. Between media it
breaks: a 16:9 canvas is 33.9 cm against a 16–18 cm text block, and is read
from metres rather than arm's length, so 8 pt on a slide subtends roughly half
the angle 10 pt body text does on paper. Scaling only the text would leave
hairline axes beside large labels, so everything measured in points scales
together (`scale_for_key`, `SLIDE_SCALE = 2.0`, see Architecture below).

If a figure genuinely needs a third scale, apply one
(`update_params(get_params(1.5))`) rather than patching individual `fontsize=`
arguments, which is how older notebooks ended up with a spread of 5 to 11.5 pt
inside one project.

### Typography: one sans for text, maths follows the medium

Decided 2026-10-18. Two families, both bundled in `_assets/fonts/`, both
open (OFL), designed as a pair by Adobe: **Source Sans 3** and **Source
Serif 4**. Nothing else, in figures, slides or thesis.

**General rules**

1. **One sans for all figure and slide text.** Source Sans 3: labels, ticks,
   legends, annotations, slide titles and bullets. Hierarchy comes from size
   and weight, never from a second sans.
2. **Maths matches the body text it sits beside.** A variable in a figure
   looks like the same variable in the paragraph or bullet next to it. This
   rule, not taste, picks the maths font.
3. **At most two families per document**, one serif and one sans, from the
   same design family.
4. **Upright for names, italic for variables.** Words, units, species and
   descriptive subscripts are upright (`$S_\mathrm{MeOH}$`,
   `$E_\mathrm{a}$`, `$\mathsf{CO_2}$`); quantities are italic.
5. **Mathtext, not `usetex`.** `text.usetex` stays off: mathtext is fast,
   needs no TeX install, and lets the preset choose the maths font.

**Per medium**

| medium | text | maths | status |
|---|---|---|---|
| print figures (`single_*`, `double_*`) | Source Sans 3 | Source Serif 4, to match the thesis body | in params now |
| slide figures (`slide_*`) | Source Sans 3 | Source Sans 3 italic, to match the slide text | **to do** |
| slides (PowerPoint text) | Source Sans 3, embedded in the pptx | Cambria Math is PowerPoint's only option; put real equations in a figure instead | **to do**: replaces Segoe UI |
| thesis body | Source Serif 4 | `unicode-math`, Latin letters, digits and Greek from Source Serif 4 | **to do**: no template yet |
| thesis headings, captions, tables | Source Sans 3 | as body | **to do** |

Why the slide maths changes: a serif $E_\mathrm{a}$ in a figure on a sans
slide is the one place the current setup looks dated, and on a slide there
is no serif body text for it to match. Why Segoe UI goes: it ships only
with Windows, so on a Mac or a conference laptop it is replaced by whatever
is there; it cannot be bundled; and the figures beside it are Source Sans 3
anyway. Source Sans 3 looks nearly the same, so nothing jumps.

**To do, in order**

1. *Slide maths in params.* In `get_params`, when `scale` is the slide
   scale, set `mathtext.rm` to `Source Sans 3`, `mathtext.it` to
   `Source Sans 3:italic`, `mathtext.bf` to `Source Sans 3:bold`, and
   `mathtext.fallback` to `stixsans` (symbols the text font lacks, such as
   the integral sign, then come from a sans). The cleanest home is a
   `math_family` argument picked by `scale_for_key`'s caller, the way the
   point sizes are.
2. *Slides.* Set the slide master's theme fonts (heading and body) to
   Source Sans 3; install it from `_assets/fonts/Source_Sans_3/` on every
   machine you present from, and tick File > Options > Save > *Embed fonts
   in the file* (all characters) for decks that leave your laptop.
3. *Thesis.* LuaLaTeX, with this preamble as the starting point:

   ```latex
   \usepackage{fontspec}
   \usepackage{unicode-math}
   \setmainfont{Source Serif 4}
   \setsansfont{Source Sans 3}
   % symbols from a complete maths font, letters from the body font
   \setmathfont{STIX Two Math}
   \setmathfont{Source Serif 4}[range=up/{latin,Latin,num}]
   \setmathfont{Source Serif 4 Italic}[range=it/{latin,Latin,greek,Greek}]
   \usepackage[version=4]{mhchem}  % \ce{} follows the text font
   % headings and captions in the sans, as the figures
   \usepackage{sectsty}\allsectionsfont{\sffamily}
   \usepackage[font=sf]{caption}
   ```

   If the thesis ends up in classic Computer Modern instead, set the print
   presets' `mathtext.fontset` to `cm`. The mismatch is the mistake, not
   either font.

The same rule set lives in the vault's `me.md` under *Text & Plot Style
Conventions*; when this section changes, carry the per-medium table there.

### Never call `fig.tight_layout()` or `fig.subplots_adjust()`

Constrained layout is on in every preset with a zero outer pad, so the drawn
content fills the canvas and the saved file is exactly the width `get_figsize`
asked for. Both of those calls warn ("The figure layout has changed to tight")
and revert the figure, after which `savefig(bbox="tight")` trims the margin and
the file lands 5-20 % narrower than requested, by an amount that depends on how
much label text that figure happens to carry. Placed at a fixed width in LaTeX
or PowerPoint it is then scaled back up, and its effective point size no longer
matches the figure beside it.

Nothing is gained by reverting. Measured on a 2×2 grid at `double`, as the
fraction of the figure width the axes actually span: constrained **0.929**,
`tight_layout()` 0.895, no engine 0.775. Constrained gives *more* plot area,
and is the only one whose saved file matches the requested width.

Tuning knobs, reached through the engine after the figure exists:

```python
fig.get_layout_engine().set(wspace=0.08, hspace=0.08)
```

| knob | unit | effect | keeps the saved size exact? |
|---|---|---|---|
| `wspace`, `hspace` | fraction of figure width/height | gap *between* panels | yes (measured 1.000) |
| `w_pad`, `h_pad` | inches | margin *outside* everything | no (1.4 % lost at 0.05 in) |
| `rect` | figure fraction | confine the layout to a sub-rectangle | no |

`wspace`/`hspace` are the equivalent of `tight_layout(w_pad=…, h_pad=…)` and
cost nothing. Avoid `w_pad`/`h_pad`: they inset the content from the canvas
edge and `savefig(bbox="tight")` trims that inset straight back off, putting
you back to a file narrower than requested.

**The rim around the file is `savefig.pad_inches`, and it is not zero.**
`SAVEFIG_PAD_IN = 0.08` in (0.16 on a slide key) is added outside the tight
bbox, so nothing sits flush against the edge of the PDF or of a notebook cell
and a figure looks finished on its own, not only inside a LaTeX float. A
*constant* pad is safe where the two knobs above are not: constrained layout
makes the tight bbox equal the canvas, so every figure grows by the same
2 × pad and two of them placed at one width still share an effective point
size. Override per call with `save_figure(..., pad=…)`; `pad=0.0` gives a file
trimmed flush to the content.

For genuine manual positioning (axes that must align pixel-for-pixel across two
figures, an inset at an exact spot), freeze the engine with
`plotting.freeze_layout(fig)`, then `fig.subplots_adjust(...)`, and save with
`bbox_inches=None`, otherwise the tight bbox deletes the margins you just set.
Do not reach for `fig.set_layout_engine("none")`: it raises `RuntimeError` once
the figure has a colorbar.

### Axis limits and ticks: set them, do not let matplotlib guess

Limits and major tick spacing are chosen *together*, with
`plotting.set_locators(ax, minor_x=…, minor_y=…, major_x=…, major_y=…)` doing
the spacing half.

- **A major tick lands on each end of the axis.** Pick the limits and the major
  spacing so the range is a whole number of intervals, e.g. `set_xlim(0.75, 2.25)`
  with `major_x=0.25`, not `(0.74, 2.34)` with `major_x=0.2`, which leaves a
  stub of an interval hanging past the last labelled tick at both ends. A
  half-interval at the end of an axis reads as an accident and makes two figures
  of the same quantity harder to compare.
- **Start at the quantity's natural zero, and end at its natural ceiling, where
  it has one.** Conversion, selectivity and yield are `0-100 %`; a mole
  fraction, a coverage or a normalised intensity is `0-1`; a count is `0-n`. Do
  not let autoscaling crop such an axis to the data range, since it exaggerates
  small differences and hides how much headroom is left. This is about the
  quantity, not about the data: a conversion that only reaches 12 % still gets a
  0-100 % axis unless the figure is specifically about resolving that 12 %, and
  then say so in a comment.

  A quantity with no natural zero is exempt and must not be forced to one:
  temperature, wavenumber, pressure on a log axis, a residual or bias, and
  anything logarithmic (`ln K`, `log10 X`, absorbance ratios) take limits from
  the data plus the first rule.

### Names on the lines before a legend

Set 2026-12-20. Label lines where they are, not through a legend: each name in
the colour of its line, as close to the line as it fits
(`plotting.label_lines(ax)`, `plotting.draw_curve_label`), and the same thing
named the same way in every panel of a figure. In-plot text gets no
background box; place it where the data leaves room instead. A legend is the
exception, for what cannot carry its name: many lines, marks too small or too
close together, a symbol set shared by all panels. Then the rule below holds.

### A legend that does not fit inside the axes goes above them, on the right

Put the legend **inside** the axes wherever it fits, in a corner the data
leaves free. When it does not fit, it goes **above the figure, right-aligned**,
as one row:

```python
plotting.legend_above(fig)                  # entries collected off the axes
plotting.legend_above(fig, handles, labels, ncol=3)
```

Not below the panels, where it competes with the x label and its ticks and is
read after the data instead of before it. Not squeezed inside at the cost of
overlapping points. Right-aligned because the axes' right edge is the one edge
every panel of a row shares with the figure itself; a centred strip is aligned
to nothing and drifts sideways as entries are added.

The helper anchors the strip *outside* the canvas, at `1 + pad` in figure
coordinates. That is the same mechanism `savefig.bbox = "tight"` gives the rest
of the library: the saved file grows to include an artist placed outside the
canvas, so the axes keep the exact rectangle `get_figsize` asked for and only
the file's height grows. `loc="outside upper center"` instead hands the strip
to constrained layout, which makes room by shrinking the panels, and a figure
built that way no longer overlays a sibling figure of the same preset.

One row is the default (`ncol` = one entry per column). If the row is too wide
for the figure, shorten the *names* first, then fall back to `ncol=`. `align=`
takes `"left"` and `"center"` for a figure whose top-right corner is already
spoken for.

### No footnotes or captions on the figure

**Do not put explanatory text on a figure.** No `fig.text` footnote, no
`supxlabel` used as a caption, no note wedged under the axes explaining what a
glyph means or how to read a panel. Ask first, and only add one when Julius
says yes.

The figure carries the plot: axis labels, tick labels, a legend of **names**,
and annotations that point at a specific datum. Anything needing a sentence is
prose, and it belongs where prose belongs, in the notebook markdown cell above
the plot, in the slide's own text, or in the paper's caption. A figure that has
to explain itself in a paragraph is being asked to do the surrounding
document's job.

Practical reasons on top of the editorial one: `savefig.bbox = "tight"` means a
long line grows the canvas sideways and silently breaks the figure's aspect
ratio, a caption sized for print is unreadable at slide scale and vice versa,
and the text has to be re-edited in two places once the same figure is reused.

A **legend entry is a name, not a sentence**: `$S_\mathrm{MF}$`, not
`$S_\mathrm{MF}$, fixed at 0.045 without an MF route`. If a key cannot be
understood from its name, explain it in the surrounding prose.

### No titles either

**Do not set a title.** No `ax.set_title` on a single-panel figure, no
`fig.suptitle`, ever. The figure is the plot. A title is the surrounding
document's job: a slide has a title box, a paper has a caption, a notebook has
the markdown cell above the one that drew the plot. Put it there and it can be
rewritten without regenerating the figure, and it comes out at the medium's own
type size rather than at the figure's.

**A panel identifier is not a title.** In a multi-panel figure the short label
saying which panel is which, the quantity, the feed, `a` / `b` / `c`, stays:
the reader needs it to read the panel at all, and it is in the same class as an
axis label or a legend entry. A one-line claim is the opposite ("every rate law
finds the same slope"): that is the argument, and the argument belongs in prose.
`save_figure` warns about both (set 2026-12-08): every `suptitle`, and an axes
title of more than `TITLE_MAX_WORDS` (6) words, which is where an identifier
stops and a heading starts.

Same reasoning as the section above, plus one of its own: a title is the first
thing that changes when a figure is reused, and a figure that has to be
regenerated to be retitled will be retitled in the wrong place instead.

### Saving

`plotting.save_figure(fig, path, name)` writes **png + pdf**. SVG is off by
default; pass `as_svg=True` only for a figure that will actually be opened in
Illustrator. Where the files go is the caller's business: `phd_execute` mirrors
its project folders into `[figure_dump]/<project>/`, and its `AGENTS.md` owns
that rule.

## Architecture

`phd_ui` is a Python library (Python ≥ 3.13, src-layout) that provides matplotlib styling, the PhD colour scheme and species colours, and colormap helpers for PhD research figures. Species renaming is not here: it lives in `phd_parser.naming.species`.

### Entry point: `initialize()`

`phd_ui.initialize()` (defined in `__init__.py`) is the intended first call in any script. It registers bundled fonts with matplotlib and applies the default `"single"` rcParams preset via `plt.rcParams.update`.

### `plotting/` — figure styling

- **`params.py`** defines `get_params(scale)`, which builds the full rcParams `dict` (font, tick, line, legend, layout, savefig) with every point-valued entry multiplied by `scale`. `BASE_PARAMS = get_params()` is the print set, kept as a name for backwards compatibility. Source Sans 3 is used for body text; Source Serif 4 for math (`mathtext`).
- **`figsize.json`** (`_assets/`) stores canonical figure widths/heights in cm. Two families: document presets — a full height × width matrix at 9 cm (`single_short`, `single`, `single_square`, `single_double`, `single_double_square`, `single_long`) and 18 cm (`double_short`, `double_single`, `double_single_square`, `double`, `double_square`, `double_long`) — and presentation presets cut from the slide body box (`slide_short`, `slide`, `slide_full`, `slide_half`, `slide_square`, `slide_two_thirds`, `slide_two_thirds_short`, plus the full-bleed `slide_full_16x9`). `SLIDE_CANVAS` and `SLIDE_BODY` in `figsize.py` hold the two boxes those slide sizes are derived from, and `tests/test_figsize.py` checks every slide key still fits the body box. See the README for a per-preset "when to use" guide.
- **`core.py`** builds the `PARAMS` dict at import time: `{key: {**get_params(scale_for_key(key)), "figure.figsize": FIGSIZE[key]} for key in FIGSIZE}`. `FIGSIZE` values are the JSON sizes converted to inches. Call `update_params_string("double")` to switch presets; it accepts `**kwargs` overrides, which apply to that call only.

  The scale attached to each key (`scale_for_key`, `SLIDE_SCALE = 2.0`) and the layout settings (`figure.constrained_layout.use` with `w_pad = h_pad = 0`, `savefig.bbox = "tight"` with `pad_inches = SAVEFIG_PAD_IN * scale`) are the mechanism behind "Plotting conventions" above. `savefig.bbox` stays `"tight"` as a safety net: under constrained layout it is a no-op on the content, but an artist deliberately placed outside the canvas grows the file rather than being silently clipped. `SAVEFIG_PAD_IN = 0.08` in is the rim outside that bbox, a constant so it cannot vary the content-to-canvas ratio between figures.
- **`core.py`** also holds the axis helpers: `set_locators`, `freeze_layout`, `legend_above`, and the reciprocal-axis pair. **`legend_above(fig)`** is the house placement for a legend that does not fit inside the axes, see "Plotting conventions" above: one row over the top of the panels, right-aligned, anchored outside the canvas so the panels keep their rectangle. Entries are collected off the figure's axes and de-duplicated by label, so a row of panels sharing one set of series needs no `handles`/`labels` argument. **`add_reciprocal_axis`** puts a second axis on a spine showing `v` where the plotted one carries `scale / (v + offset)`; **`add_inverse_temperature_axis`** is that with the temperature conversion and the house label pre-filled, for van 't Hoff and Arrhenius plots. Both default to `hide_primary=True`, which is nearly always right: `xtick.top`/`ytick.right` are on, so otherwise a second unlabelled set of reciprocal ticks interleaves with the new ones.
- **`freeze_layout(fig)`** stops constrained layout re-running, for anything positioned from measured geometry (rotated curve labels, gaps sized from rendered text). Draw once, freeze, then place. **Use it instead of `fig.set_layout_engine("none")`**, which raises `RuntimeError` the moment the figure has a colorbar; this installs a placeholder engine carrying the current engine's own flags, the way `Figure.tight_layout` restores itself.
- **`draw.py`**: `draw_peak`, `draw_vscale` (vertical intensity scale bar), `draw_colorbar`.
- **`curve_label.py`** (rewritten 2026-12-08, was `draw_curve_label` in `draw.py`): direct labels on curves by constrained search. **`draw_curve_label(ax, x, y, text)`** resamples the curve in display space, slides a label-long window along it and scores one candidate per allowed side (`on`, `above`, `below`, `start`, `end`) and form (rigid, or bent glyph by glyph). Hard: inside the axes, clear of lines, markers, texts and the legend (`clearance`), not cutting its own curve, a rigid label on the line only where the curve stays within `max_deviation` text heights of it, a bent one no tighter than `min_radius`. Soft (`WEIGHTS`, `weights=` per call): distance from `at_x`/`at_fraction`, tilt, deviation, turning and inflections, a price for bending, clearance, and ambiguity (another line nearer than its own). The rules are Imhof's for line labels as formalised by Wolff et al. (UU-CS-2001-44). What the label may do is one argument each: `slide`, `side` (or a tuple to choose from, `"auto"`), `align`, `rotate`/`max_angle`, `bend` (`"auto"` lets the cost decide), `knockout` (`"gap"` breaks the given `line`, `"halo"` strokes the text in the background colour and lets it cross other lines). Returns a `CurveLabel` (`.text`, `.texts`, `.terms`, `.violations`, `.considered`, `.remove()`); with nothing feasible it warns and draws the least bad candidate, ranked by overlap depth. **`label_lines(ax)`** labels every named line: all orders up to `exhaustive=4` lines, else greedy most-constrained first plus `sweeps` of re-placement. Measures rendered geometry, so draw and `freeze_layout` first. Worked examples: `phd_execute/runs_tutorials/dataviz/fig_curve-labels.ipynb`.
- **`export.py`**: `save_figure(fig, path, name)` writes **PNG and PDF** (`as_png=True`, `as_pdf=True`), always with a tight bbox and the preset's rim; `pad=` overrides that rim for one call and `pad=0.0` trims flush. **SVG is off by default** (`as_svg=False`): pass `as_svg=True` only when a figure is actually going to be edited downstream, e.g. in Illustrator. SVGs of these figures are large and were being written on every save for no reason.
- **`matrix.py`**: block diagrams of matrix equations, added 2026-10-18 for the chemometrics tutorials. `draw_matrix(ax, x, y, rows, cols, label)` draws one matrix as a rectangle whose drawn width and height stand for its columns and rows (the caller picks drawn sizes, a 101 × 201 data matrix with three species would make the factors invisible), with optional dimension labels, a title and highlighted column or row `Stripe`s; `draw_matrix_equation(ax, [Term(...), "=", Term(...), Term(...), "+", Term(...)])` lays a whole equation out left to right (`align` top, centre or bottom), operators as text one unit wide or `(text, width)` for a long one, and sets equal aspect and no frame unless `autoscale=False` (several equations on one axes, the caller sets the limits). Fill `light`, edge `dark`, symbol `darkest` of the term's colour family; line widths follow the preset scale like `molecule.py`. Returns an `Equation` with the `Block`s (edges, centre, and every artist drawn for the block, so a reveal step can toggle it) and the operator texts. The MCR tutorials in `phd_execute/runs_tutorials/chemometrics/mcr/` are the worked examples.

### `sketch/`: schematic drawings as structured SVG

Added 2026-10-19. Surfaces, particles, vacancies and sites written as SVG directly, not through matplotlib, because a sketch is meant to be read, reused and finished by hand. Pure standard library plus `colors.ATOMS`.

- **`scene.py`**: `Scene(width_mm, height_mm, pm_per_mm=65)`, or `Scene.from_figsize(key, height_mm=...)` so a sketch shares a column width with the figures and gets the slide 2x scale from the key. `ions=("Ga3+", "O2-")` draws those elements at their ionic radius from `colors.IONS`, everything else covalent, both compressed (`size_exponent`, default `SIZE_EXPONENT`; 1.0 for true sizes); `radii={...}` overrides as given. `atoms={"Ga": replace(ATOMS["Ga"], fill=..., edge=..., light=...)}` overrides colours for that scene only (added 2026-11-04). **Ga is sky blue `#69c5ff` since 2026-11-04** (was CPK pink `#be7e7f`, which made GaOx on Cu all reds; reason and source in the `colors/atoms.py` docstring). `Placed.nearest(x, symbol=...)` finds the drawn atom nearest a spot, for leaders. One radius per element per scene. **User units are pm** (the viewBox), the `<svg>` carries the final size in mm, y grows downwards. Text and line widths are given in pt at final size (`scene.pt`). `scene.panel(name, x, y, w, h, title=name)` is a layer (`panel-<name>`, Inkscape layer attributes) in its own coordinates; `panel.part(name)` returns one of `PANEL_PARTS` (`support`, `particles`, `adsorbates`, `defects`, `sites`, `labels`), always at its fixed z-order, the first five clipped to the frame. Atoms are `<use>` references to one `<symbol>` per element and state (`plain`, `ox` = `ATOMS[x].light` with a dashed edge); all colours are one CSS block generated from `ATOMS` at write time. Text markup: `GaO_x`, `Cu^{δ+}`. `scene.save(dir, name)` writes `<name>.svg` **and `<name>.png`** (set 2026-11-09, Julius wants PNGs always): the PNG is rendered by `svg_to_png` with resvg (`resvg-py`) at 300 dpi, transparent, from the fonts in `_assets/fonts` only, system fonts skipped, so it looks the same on Windows and Linux; `png=False` or `dpi=` to change; `_repr_svg_` shows it in a notebook.
- **`primitives.py`**: `slab` (one element hex packed, two as a checkerboard, runs edge to edge, `omit=[(row, col)]` for vacancies), `stack` (particle or island, rows bottom first, `ox="base"` for the contact row), `rest_y` (centre line of a row resting on a slab), `vacancy`/`vacancies` (dashed ring per omitted position), `site` (blue ring, `BLUE.line`), `label`, `leader`, `arrow`. Every call wraps its output in a named child group, and atom-placing calls return a `Placed` with every position (`.at(row, col)`, `.row(0)`), so labels and vacancies go on real lattice positions.
- **`primitives.molecule(group, projection, x, y)`** draws a projected molecule from `structure` (below) as ball and stick, atoms and bonds in painter's order with ids from the atom labels (`<name>.C1`, `<name>.C1-O2`), bonds styled from `BOND_STYLES`; returns the scene position of every atom by label. Sticks are trimmed to the two sphere surfaces in 3D and sorted between their far and near atom, so a stick coming out of a ball towards the viewer runs over it and disappears into the near ball at the right place; wedges and hashes are trimmed to the discs in 2D. **`spin(group, frames, x, y, period_s)`** writes a turning molecule as an animated SVG (one group per frame, SMIL visibility), which plays by itself in a browser or Obsidian; no encoder. **`angle_mark(group, vertex, a, b, text)`** draws an angle arc with its value; label it with the true 3D angle (`Molecule.angle`).
- **`sheet.py`**: `atom_sheet()`, every element in both states plus vacancy and site ring, and a row of the `IONS` at their ionic radius; `example/sketch_atoms.py` writes it to `docs/sketch/atoms.svg`, the library to copy atoms from when drawing by hand in Illustrator. Re-run after any change to `colors/atoms.py`.

**A generated SVG is regenerated, never edited and saved back.** Illustrator rewrites SVG on save (`cls-1`, ...) and loses the group structure. Place the SVG in an Illustrator (or Inkscape) document and put hand additions on a layer of your own there. Worked example: `phd_execute/runs_cuga/fig_2026-10-19_surface-models.ipynb`.

### `structure/`: 3D molecules, viewed and styled freely, drawn in any format

Added 2026-10-20, restructured the same night into one pipeline of plain data, so SVG, matplotlib and a web frontend (IR-bands) draw exactly the same thing:

```
molecule.py  read XYZ / MOL / SDF, load(name), Molecule (pm; labels C1, O2 like Jmol; distance, angle, dihedral)
view.py      project(mol, plane, rotate, turn, tip, rotations=[(axis, deg), ...], flip, mirror, perspective) -> Projection
             skeletal(p)  wedge and hash;  spin(mol, plane, n, about="turn")  frames of a rigid turn
look.py      Look / AtomLook / BondLook: every property overridable per element, atom label, bond kind, bond ("C1-O2")
render.py    render(p, look, pm_per_pt) -> Drawing of Circle / Line / Polygon, back to front;  frames_to_json
export.py    export(p, dir, name, ("svg","png","pdf"), letters=False);  export_spin(frames, dir, name, ("svg","gif"))
library.py   view(name, which), views(name), save(name, mol, views_), write_mol;  stored views in _assets/molecules/views.json
model3d.py   export_glb(view or molecule, path, look): real 3D glTF (.glb) for PowerPoint 3D models (Turntable spins about the vertical, so export an upright view), Blender, the web
```

- **Views are rigid rotations.** `plane` lays two or three atoms flat with their true angles, then `rotate` (z, in the drawing), `turn` (y, vertical), `tip` (x; positive brings the top towards the viewer), then any `rotations`. A test recovers every 3D distance from (x, y, depth). `skeletal` is the one convention that moves atoms (out-of-plane terminal atoms fanned 50° at full bond length), and it says so.
- **Look.** Defaults are the atom convention (`ATOMS` colours, compressed radii, `BALL_SCALE`, `BOND_STYLES`); override fill, edge, edge width and dash, opacity, true radius (`ions=` for ionic), radius factor per element (`elements`) or per atom (`atoms`, by label); colour, width, lines, spacing, dash, opacity, cap per kind (`kinds`) or per bond (`bonds`); `depth_cue` (radii only, normalised by the molecule's reach so an atom on a spin axis keeps its size), `ball_scale`, `size_exponent`, `stereo_width_pt`, `hash_step_pt`, `trim`.
- **Bond ends.** A stick runs from the centre of its nearer atom (hidden under it) to the surface of its farther atom in 3D, drawn over the far ball and under the near one; wedges and hashes run centre to centre under both balls. Nothing stops short of a ball.
- **Backends draw `render` output only:** `sketch.molecule` / `sketch.spin` (structured SVG, ids from atom labels, explicit fill/stroke/opacity), `plotting.draw_projection` / `plotting.save_spin_gif` (matplotlib, Pillow for GIF, no browser or Cairo), `frames_to_json` (`{"unit": "pm", "y": "up", "frames": [{"items": [...]}]}`, stable ids per atom and bond across frames). For IR-bands the better long-term route is to port `view` + `render` (a few hundred lines of plain maths) to TypeScript and rotate live in the browser; the JSON frames are the stopgap and the reference to test that port against.
- **Library.** Bundled geometries, each with its source in its title line: methanol (Venkateswarlu & Gordy, J. Chem. Phys. 1955), water (Hoy & Bunker, J. Mol. Spectrosc. 1979), methane (Hirota, J. Mol. Spectrosc. 1979), formaldehyde (C=O; Gurvich, Veyts & Alcock 1989), all from NIST CCCBDB, and CO (C≡O, r_e from the NIST WebBook diatomic constants, Huber & Herzberg 1979). Added 2026-11-04: CO₂ (r_e, Graner, Rossetti & Bailly, Mol. Phys. 1986), H₂ (r_e, NIST WebBook, Huber & Herzberg 1979), carbonate (calcite, Effenberger et al., Z. Kristallogr. 1981), formate (sodium formate X-ray, Markila 1974; C–H from aqueous DCOO⁻ neutron, Kameda et al. 1996), carboxylate CO₂•⁻ (computed, Sommerfeld et al., PCCP 2004), carboxyl trans-HOCO (COOH; r₀ from rotational spectra, McCarthy et al., J. Chem. Phys. 2016; view `flat` has C down as adsorbed) and methoxy (computed, Jackels 1982, listed by CCCBDB under experimental); the delocalised C–O of carbonate, formate and carboxylate as `partial`. **`export(..., letters=True)`** writes each element symbol inside its atom, H included, in `Atom.text` (IR-bands style), in SVG, PNG and PDF; PDFs embed TrueType (`pdf.fonttype` 42) so the symbols stay editable in Illustrator. `AtomLook(text=...)` sets the symbol colour per element or atom (for one-hue styles). Stored view `leaning` for methanol and methoxy: `upright` plus 12° in the drawing plane, as in the Part II icon. `save` refuses a molecule without a source in its title. Surface species go in the same way once there is a geometry (adsorbate plus the surface atoms it binds to, one file).
- **No drawings live in `phd_ui`.** Every molecule figure, trial and preview is a notebook in `phd_execute`: concept sketches in `runs_tutorials/` (`physics/`, `catalysis/`, `thermodynamics/`), project sketches in their project (molecules and spins in `runs_spectral-band-atlas/`, surface models in `runs_cuga/`). `runs_sketches/` was dissolved on 2026-10-25.

### `text.py`

`cite(first_author, journal, year, lead=None, *, second_author=None, et_al=True)` builds the house citation string of "Text & plot style conventions": `Vico van Berkel et al. (Urakawa), J. Catal. 2024`, `Maeder & Zilian, Chemom. Intell. Lab. Syst. 1988`, `Noda, Appl. Spectrosc. 1993`. Exposed as `phd_ui.text`.

### `colors/` — color utilities

- **`scheme.py`**: the PhD colour scheme. Ten `ColorFamily` hues, each with the four fill tones `light`/`base`/`dark`/`darkest` and the line tone `line`; `SCHEME` keys them by name, `SCHEME_COLORS` lists the base tones, `SCHEME_LINE` the line tones in the cycle order that keeps adjacent entries apart under normal and colour-deficient vision (brute-forced over all orders, worst adjacent OKLab dE x100 of 17.6 normal / 9.2 simulated). `params.py` imports `SCHEME_LINE` for `axes.prop_cycle`, which is why `preview.py` imports plotting lazily inside its functions: the other way round would be a circular import.
- **`base.py`**: `SPECIES` maps species abbreviations (H2, CO, MeOH, …) to a `Species` with `color` (line tone, for traces) and `fill` (fill tone, for drawings), both looked up from the scheme so hue encodes role. `SPECIES_COLORS` and `SPECIES_FILL_COLORS` are the flat `{name: hex}` views.
- **`nature.py`**: `NATURE`, the Nature-branded palette (eleven six-step families: background, main accents, extended) for conceptual drawings in Nature's house style, with `nature_colors` and `nature_cmap`. The values are those of `hoanglongcao/nature-plot-style`, read off Nature's palette SVG; the guide is `docs/natrev-artworkguide.pdf`.
- **`wong.py`**: `WONG`, the eight colours of Wong (2011, *Nature Methods*, the Okabe-Ito set), with the paper's accessibility rules mapped onto the scheme in the docstring. Paper at `docs/wong2011-color-blindness.pdf`.
- **`atoms.py`**: `ATOMS` and `BOND_STYLES`, the one reference for drawing atoms and bonds (figures, IR-bands, Illustrator). CPK hues toned to the scheme, flat fill plus darker edge, carbon `GREY.darkest` and never black, true radius = covalent radius (Cordero 2008), **drawn compressed**: `drawn_radius_pm(r) = SIZE_REFERENCE_PM * (r / SIZE_REFERENCE_PM) ** SIZE_EXPONENT` (130 pm, 0.5; `Atom.drawn_pm`), so every size ratio becomes its square root and differences are indicated, not to scale (H against O 2.1 to 1.5). `IONS` (`get_ion`) adds effective ionic radii (Shannon, Acta Crystallogr. A 1976) for the ions that come up (`O2-`, `Ga3+`, `Cu+`, `Cu2+`, `Zn2+`, `Al3+`, `In3+`, `Ni2+`, CN VI unsuffixed, `(IV)` suffix for tetrahedral), drawn in their element's colour: an oxide lattice is drawn ionic, so O2- is the large ion, while a metal beside it stays covalent. Ball and stick draws `drawn_pm * BALL_SCALE` (0.38, which keeps C at its former size) with centres at the true bond length (`bond_length_pm`), so the visible bond is about half the centre distance; 1.0 is space-filling. IR-bands has its own radius table (`ELEMENT_RADIUS_PM`) and does not follow the compression yet. Symbols go inside an atom only from `LABEL_MIN_DIAMETER_MM = 4` mm at final size, never in H. IR-bands' `frontend/src/lib/elementColors.ts` copies these colours: change them here first. `plotting/molecule.py` holds `draw_atom`, `draw_bond`, `draw_molecule` (pm, equal aspect, bonds under atoms, line widths follow the preset scale).
- **`preview.py`**: `plot_swatches`, `plot_ramps`, `plot_demo`, `plot_species`, `plot_nature`, `plot_wong`, `plot_atoms` and `save_previews`; `example/color_scheme.py` writes them into `docs/colorscheme/`.
- **`manipulation.py`**: `hex_to_rgb` / `rgb_to_hex` (supports `"int"` and `"float"` modes), `adjust_saturation` (absolute or relative HSV saturation), `create_saturation_palette`.
- **`cmaps.py`**: `create_colormap_from_color` (saturation ramp around a base hex color) and `create_colormap_from_cmap` (sub-sample an existing matplotlib colormap). Both return either a `LinearSegmentedColormap` or a hex list depending on `as_hex`.

### `fonts/`

`load_fonts(fonts_dir)` recursively finds all `.ttf`/`.otf` files under the given directory and registers them with `matplotlib.font_manager`. Called automatically by `initialize()`.

### `icons.py`: status icons for slides

Added 2026-12-12. Six round icons for where a project or a piece of writing stands: `done` (green disc, check), `ongoing` (amber ring, right half filled), `not_started` (grey dashed ring), `further_developing` (purple disc, arrow up and out), `writing_planned` (blue dashed ring, pencil outline), `writing_completed` (blue disc, pencil). Colours are the `.line` tones from `colors.scheme`; every state also differs in shape, so the set reads in greyscale. Plain SVG in a 100 x 100 box, standard library only. Two variants: `filled` (white glyph on the disc) and `cutout` (glyph cut out with an SVG mask, slide background shows through; ring icons look the same in both). `svg(name, variant, size_mm=30)` returns one document, `export(dir, size_mm=30, dpi=900)` writes `status_<name>_<variant>.svg` and `.png` for all of them (PNG via `sketch.scene.svg_to_png`, transparent). `example/status_icons.py` exports into `[figure_dump]/phd_ui/icons/`. A program that does not draw SVG masks (possibly PowerPoint) gets the cutout PNG instead.

### Assets (`_assets/`)

| File | Contents |
|------|----------|
| `figsize.json` | Figure size presets in cm |
| `fonts/Source_Sans_3/` | Body/UI font |
| `fonts/Source_Serif_4/` | Math text font |
| `logos/` | Institution logos and `logos.json` (source and usage rules per logo); read through `phd_ui.logos.path()` |
