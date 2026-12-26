"""
Export the slide status icons (done, ongoing, not started, further developing,
writing planned, writing completed) into the shared figure dump.

Writes ``status_<name>_<variant>.svg`` and ``.png`` for both variants
(``filled``, ``cutout``) into ``[figure_dump]/phd_ui/icons/``. Run from anywhere:

    python example/status_icons.py
"""

from pathlib import Path

from phd_ui import icons

DUMP = Path(r"C:\Users\jsommer1\OneDrive\02_Projects\[UniZeug]\2024_PhD\01_Project\[figure_dump]") / "phd_ui" / "icons"

# 30 mm icons, PNG at 900 dpi (about 1060 px), transparent background
written = icons.export(DUMP, size_mm=30.0, dpi=900.0)
print(f"wrote {len(written)} files to {DUMP}")
