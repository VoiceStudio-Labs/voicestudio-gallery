#!/usr/bin/env python3
"""Draw the README art (banner + pack cards) from manifest.json.

    python scripts/render_readme_art.py          # writes assets/banner.svg, assets/packs.svg
    python scripts/render_readme_art.py --check  # exit 1 if they are out of date

The art is generated so its numbers (voices, languages, packs) can never drift
from the manifest; the curation bot reruns this when it adds a voice and a test
fails if the committed files are stale. Waveforms are seeded from voice ids:
decorative, stable, and never a real audio meter.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from xml.sax.saxutils import escape

_ROOT = Path(__file__).resolve().parents[1]
_OUT = _ROOT / "assets"

SANS = "'Segoe UI', Inter, -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Consolas, 'Liberation Mono', monospace"
INK = ("#c6b3ea", "#a6bedf", "#9dcec4", "#e5b29f")

# ISO 639-1 for the corner chips; unknown languages fall back to two letters.
LANG_CODES = {
    "english": "EN", "portuguese": "PT", "dutch": "NL", "turkish": "TR", "polish": "PL",
    "vietnamese": "VI", "indonesian": "ID", "swedish": "SV", "greek": "EL", "ukrainian": "UK",
    "czech": "CS", "romanian": "RO", "danish": "DA", "finnish": "FI", "french": "FR",
    "german": "DE", "spanish": "ES", "italian": "IT", "japanese": "JA", "korean": "KO",
    "chinese": "ZH", "arabic": "AR", "hindi": "HI", "russian": "RU",
}
ACCENT_CODES = {"british": "GB", "american": "US", "australian": "AU", "canadian": "CA", "indian": "IN", "irish": "IE"}


def _language(item: dict) -> str:
    return item.get("language") or item.get("facets", {}).get("lang") or "English"


def peaks(seed: str, count: int) -> list[float]:
    """Speech-like bar heights in [0, 1], stable for a given seed."""
    out: list[float] = []
    block = b""
    counter = 0
    phrase = 0
    while len(out) < count:
        if not block:
            block = hashlib.sha256(f"{seed}:{counter}".encode()).digest()
            counter += 1
        value, block = block[0] / 255, block[1:]
        if phrase <= 0:
            phrase = 4 + int(value * 7)
            continue
        phrase -= 1
        out.append(0.06 if phrase == 0 else 0.22 + value * 0.78)
    return out


def _gradient(gid: str) -> str:
    stops = "".join(f'<stop offset="{i / (len(INK) - 1):.2f}" stop-color="{c}"/>' for i, c in enumerate(INK))
    return f'<linearGradient id="{gid}" x1="0" x2="1" y1="0" y2="0">{stops}</linearGradient>'


def _bars(values: list[float], x0: float, width: float, mid: float, height: float) -> str:
    step = width / len(values)
    bar = max(1.2, step * 0.55)
    rects = []
    for index, value in enumerate(values):
        h = max(2.0, value * height)
        rects.append(
            f'<rect x="{x0 + index * step:.1f}" y="{mid - h / 2:.1f}" width="{bar:.1f}" height="{h:.1f}" rx="{bar / 2:.1f}"/>'
        )
    return "".join(rects)


def banner(manifest: dict) -> str:
    items = manifest["items"]
    languages = len({_language(i) for i in items})
    recorded = sum(1 for i in items if i.get("type") == "voice")
    values: list[float] = []
    for item in items:
        values.extend(peaks(item["id"], 7))
        values.append(0.04)
    W, H = 1280, 400
    sub = f"{len(items)} voices · {languages} languages · {recorded} recorded by the community · free & open"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="VoiceStudio Gallery: {escape(sub)}">
<defs>
{_gradient("ink")}
<linearGradient id="title" x1="0" x2="1" y1="0" y2="0"><stop offset="0.35" stop-color="#f4f5f8"/><stop offset="0.75" stop-color="#c6b3ea"/><stop offset="1" stop-color="#9dcec4"/></linearGradient>
<radialGradient id="glowA" cx="0.85" cy="0.1" r="0.6"><stop offset="0" stop-color="#7c5cc4" stop-opacity="0.35"/><stop offset="1" stop-color="#7c5cc4" stop-opacity="0"/></radialGradient>
<radialGradient id="glowB" cx="0.05" cy="1" r="0.55"><stop offset="0" stop-color="#2f8f80" stop-opacity="0.28"/><stop offset="1" stop-color="#2f8f80" stop-opacity="0"/></radialGradient>
<linearGradient id="fade" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0.1" stop-color="#fff"/><stop offset="0.9" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="sheen" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0.5" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="edges"><rect x="0" y="0" width="{W}" height="{H}" fill="url(#fade)"/></mask>
<mask id="pass"><rect x="-320" y="0" width="320" height="{H}" fill="url(#sheen)"><animate attributeName="x" from="-320" to="{W}" dur="7s" repeatCount="indefinite"/></rect></mask>
<clipPath id="card"><rect width="{W}" height="{H}" rx="28"/></clipPath>
</defs>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="#0b0b10"/>
<rect width="{W}" height="{H}" fill="url(#glowA)"/>
<rect width="{W}" height="{H}" fill="url(#glowB)"/>
<g mask="url(#edges)">
<g fill="url(#ink)" opacity="0.26">{_bars(values, 40, W - 80, 318, 96)}</g>
<g fill="url(#ink)" mask="url(#pass)">{_bars(values, 40, W - 80, 318, 96)}</g>
</g>
</g>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="27.5" fill="none" stroke="#ffffff" stroke-opacity="0.08"/>
<text x="72" y="92" fill="#d6dcff" fill-opacity="0.72" font-family="{MONO}" font-size="15" letter-spacing="4">VOICESTUDIO GALLERY</text>
<text x="70" y="168" fill="url(#title)" font-family="{SANS}" font-size="66" font-weight="700" letter-spacing="-2">Voices to start from.</text>
<text x="72" y="214" fill="#f4f5f8" fill-opacity="0.62" font-family="{SANS}" font-size="21">{escape(sub)}</text>
</svg>
"""


def _chips(pack_items: list[dict]) -> list[str]:
    langs = sorted({_language(i) for i in pack_items}, key=str.lower)
    codes = [LANG_CODES.get(l.lower(), l[:2].upper()) for l in langs]
    if len(codes) == 1:  # one language: show the accents instead, when there are any
        accents = []
        for item in pack_items:
            accent = (item.get("facets", {}).get("accent") or "").split(" ")[0].lower()
            code = ACCENT_CODES.get(accent)
            if code and code not in accents:
                accents.append(code)
        codes += accents
    return codes


def packs_card(manifest: dict) -> str:
    by_id = {i["id"]: i for i in manifest["items"]}
    packs = manifest.get("packs", [])[:3]
    W, H, gap = 1280, 320, 20
    cw = (W - gap * (len(packs) - 1)) / max(1, len(packs))
    cards = []
    for index, pack in enumerate(packs):
        members = [by_id[i] for i in pack.get("item_ids", []) if i in by_id]
        x = index * (cw + gap)
        recorded = all(m.get("type") == "voice" for m in members)
        langs = len({_language(m) for m in members})
        label = ("recorded voices, ready to clone" if recorded else "designed voices") + (f" · {langs} languages" if langs > 1 else "")
        chips = _chips(members)
        chip_svg = []
        cx, cy = x + 32, 196
        for code in chips:
            w = 14 + 9.5 * len(code)
            if cx + w > x + cw - 28:
                cx, cy = x + 32, cy + 32
            chip_svg.append(
                f'<rect x="{cx:.1f}" y="{cy}" width="{w:.1f}" height="24" rx="7" fill="none" stroke="#ffffff" stroke-opacity="0.16"/>'
                f'<text x="{cx + w / 2:.1f}" y="{cy + 16.5}" text-anchor="middle" fill="#f4f5f8" fill-opacity="0.75" font-family="{MONO}" font-size="12" font-weight="600" letter-spacing="1">{escape(code)}</text>'
            )
            cx += w + 8
        # A fixed bar count, so a two-voice pack draws as finely as a 24-voice one.
        values: list[float] = []
        for round_ in range(64):
            if len(values) >= 64 or not members:
                break
            for m in members:
                values.extend(peaks(f'{m["id"]}:{round_}', 4))
        values = values[:64]
        cards.append(f"""<g>
<rect x="{x:.1f}" y="0.5" width="{cw:.1f}" height="{H - 1}" rx="24" fill="#0f0f14" stroke="#ffffff" stroke-opacity="0.09"/>
<g opacity="0.2" fill="url(#ink)">{_bars(values or [0.2], x + 24, cw - 48, H - 30, 30)}</g>
<text x="{x + 32:.1f}" y="58" fill="#d6dcff" fill-opacity="0.7" font-family="{MONO}" font-size="13" letter-spacing="3">{escape(pack["name"].upper())}</text>
<text x="{x + 30:.1f}" y="134" fill="url(#ink)" font-family="{SANS}" font-size="72" font-weight="700" letter-spacing="-3">{len(members)}</text>
<text x="{x + 32:.1f}" y="168" fill="#f4f5f8" fill-opacity="0.66" font-family="{SANS}" font-size="18">{escape(label)}</text>
{"".join(chip_svg)}
</g>""")
    summary = ", ".join(f'{p["name"]}: {len(p.get("item_ids", []))} voices' for p in packs)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{escape(summary)}">
<defs>{_gradient("ink")}</defs>
{"".join(cards)}
</svg>
"""


def render(manifest: dict) -> dict[str, str]:
    return {"banner.svg": banner(manifest), "packs.svg": packs_card(manifest)}


def main(argv: list[str]) -> int:
    manifest = json.loads((_ROOT / "manifest.json").read_text(encoding="utf-8"))
    files = render(manifest)
    if "--check" in argv:
        stale = [name for name, svg in files.items()
                 if not (_OUT / name).exists() or (_OUT / name).read_text(encoding="utf-8") != svg]
        if stale:
            print(f"✗ README art is out of date: {', '.join(stale)} — run python scripts/render_readme_art.py")
            return 1
        print("✓ README art matches the manifest.")
        return 0
    _OUT.mkdir(exist_ok=True)
    for name, svg in files.items():
        (_OUT / name).write_text(svg, encoding="utf-8", newline="\n")
        print(f"wrote assets/{name}")
    return 0


if __name__ == "__main__":
    # Windows consoles default to a legacy codepage that cannot print ✓/✗.
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main(sys.argv[1:]))
