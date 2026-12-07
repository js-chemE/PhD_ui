"""Logos of the institutions behind the work: TU Delft, ARC CBBC, BASF, Shell, NWO.

The files live in ``_assets/logos/<org>/<variant>.<fmt>``. ``logos.json`` beside
them records where each one came from and the usage rules that go with it;
read it before placing a logo on a slide, poster or page.

Only TU Delft is bundled as a vector file. The partner logos are raster files
as supplied, so ask for ``fmt="png"`` there.
"""

from pathlib import Path

LOGOS_DIR = Path(__file__).resolve().parent / "_assets" / "logos"


def available() -> dict[str, dict[str, list[str]]]:
    """
    List the bundled logos.

    Returns
    -------
    dict[str, dict[str, list[str]]]
        ``{org: {variant: [formats]}}``, e.g.
        ``{"tudelft": {"standard": ["png", "svg"], ...}, ...}``.
    """
    found: dict[str, dict[str, list[str]]] = {}
    for file in sorted(LOGOS_DIR.glob("*/*.*")):
        found.setdefault(file.parent.name, {}).setdefault(file.stem, []).append(file.suffix[1:])
    return found


def path(org: str, variant: str = "standard", fmt: str = "svg") -> Path:
    """
    Path of one logo file.

    Parameters
    ----------
    org : str
        Organisation key: ``"tudelft"``, ``"arccbbc"``, ``"basf"``, ``"shell"``
        or ``"nwo"``.
    variant : str, default "standard"
        Logo variant, e.g. ``"standard"``, ``"black"``, ``"white"`` or
        ``"international"`` for TU Delft.
    fmt : str, default "svg"
        File format, ``"svg"`` or ``"png"``.

    Returns
    -------
    pathlib.Path
        The existing file.

    Raises
    ------
    KeyError
        If that organisation, variant or format is not bundled. The message
        lists what is.
    """
    file = LOGOS_DIR / org / f"{variant}.{fmt}"
    if not file.is_file():
        raise KeyError(f"no logo {org}/{variant}.{fmt}; available: {available()}")
    return file
