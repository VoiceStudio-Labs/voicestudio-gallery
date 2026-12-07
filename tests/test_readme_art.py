"""The README art is drawn from the manifest and must not drift from it."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))

import json  # noqa: E402
import xml.dom.minidom  # noqa: E402

from render_readme_art import _ROOT, main, render  # noqa: E402


def _manifest():
    return json.loads((_ROOT / "manifest.json").read_text(encoding="utf-8"))


def test_committed_art_matches_the_manifest():
    assert main(["--check"]) == 0, "run: python scripts/render_readme_art.py"


def test_art_is_valid_svg_and_counts_the_voices():
    manifest = _manifest()
    files = render(manifest)
    for svg in files.values():
        xml.dom.minidom.parseString(svg)
    assert f"{len(manifest['items'])} voices" in files["banner.svg"]
    for pack in manifest["packs"][:3]:
        assert pack["name"].upper() in files["packs.svg"]


def test_rendering_is_deterministic():
    assert render(_manifest()) == render(_manifest())
