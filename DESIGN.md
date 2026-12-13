# Design: phd_ui

The locked system. This is Julius's plotting and drawing library and the origin of his PhD visual style, not a website: Hallmark has nothing to build here. If it runs anyway, or a web project borrows this style, it reads this file first and works inside it.

## System
- Genre: custom, scientific figures, slides and sketches in one house style.
- Theme: none. Do not deal a theme, pick fonts or propose a direction.

## Tokens
- Colours: `src/phd_ui/colors/scheme.py`, ten hues with four fill tones (`light`, `base`, `dark`, `darkest`) and one line tone (`line`). Lines and markers take `.line`, fills take a fill tone. Species colours: `colors/base.py`; atoms: `colors/atoms.py`.
- Type: Source Sans 3 and Source Serif 4, bundled in `src/phd_ui/_assets/fonts/`. Nothing else.
- Sizes: `src/phd_ui/_assets/figsize.json` through `plotting.get_figsize`.
- Projects that copy the scheme (web-site-demos `assets/tokens.js`, IR-bands `elementColors.ts`) change here first.

## Rules
`DEVELOPMENT.md` is the authority: Text and plot style conventions, Plotting conventions, Typography. The same text rules live in the vault's `me.md` and the style guide note `100 Notes/My PhD Style Guide.md`.

## Hallmark in this repo
- No `tokens.css`, no CSS stamp, no `.hallmark/` folder.
- Do not change the scheme, the fonts or the presets as part of a build; a style change is decided by Julius and carried into the copies above.
- `audit` only when Julius names it; it reports and changes nothing.
