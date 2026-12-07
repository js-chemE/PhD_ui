import json

import pytest

from phd_ui import logos

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def test_every_bundled_logo_is_what_its_name_says():
    found = logos.available()
    assert set(found) == {"tudelft", "arccbbc", "basf", "shell", "nwo"}
    for org, variants in found.items():
        for variant, formats in variants.items():
            for fmt in formats:
                head = logos.path(org, variant, fmt).read_bytes()[:512]
                if fmt == "png":
                    assert head.startswith(PNG_MAGIC), f"{org}/{variant}.png is not a PNG"
                else:
                    assert b"<svg" in head, f"{org}/{variant}.svg is not an SVG"


def test_tudelft_comes_as_vector_and_raster_in_every_variant():
    for variant, formats in logos.available()["tudelft"].items():
        assert formats == ["png", "svg"], variant


def test_manifest_covers_every_organisation():
    manifest = json.loads((logos.LOGOS_DIR / "logos.json").read_text(encoding="utf-8"))
    assert set(manifest) == set(logos.available())
    for org, entry in manifest.items():
        assert entry["source"] and entry["rules"], org


def test_missing_logo_says_what_exists():
    with pytest.raises(KeyError, match="tudelft"):
        logos.path("basf", "standard", "svg")
