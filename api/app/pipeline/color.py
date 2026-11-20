"""Colour maths. Port of the pack's lib/color.ts (04-foundation section 7) plus HSL lightness."""
from __future__ import annotations

import colorsys

DARK_INK = "#0B0B0C"
LIGHT_INK = "#FFFFFF"


def hex_to_rgb(hex_colour: str) -> tuple[int, int, int]:
    h = hex_colour.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        raise ValueError(f"not a 3/6-digit hex colour: {hex_colour!r}")
    n = int(h, 16)
    return (n >> 16) & 255, (n >> 8) & 255, n & 255


def to_hex(r: float, g: float, b: float) -> str:
    return "#" + "".join(f"{max(0, min(255, round(v))):02X}" for v in (r, g, b))


def _channel(c: int) -> float:
    s = c / 255
    return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4


def luminance(hex_colour: str) -> float:
    r, g, b = hex_to_rgb(hex_colour)
    return 0.2126 * _channel(r) + 0.7152 * _channel(g) + 0.0722 * _channel(b)


def contrast(a: str, b: str) -> float:
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def readable_on(background: str, dark: str = DARK_INK, light: str = LIGHT_INK) -> str:
    return dark if contrast(background, dark) >= contrast(background, light) else light


def ensure_contrast(accent: str, background: str, minimum: float = 3.0) -> str:
    """Nudge accent toward lighter (dark bg) or darker (light bg) until it reaches `minimum`."""
    r, g, b = (float(c) for c in hex_to_rgb(accent))
    lighten = luminance(background) < 0.5
    for _ in range(20):
        if contrast(to_hex(r, g, b), background) >= minimum:
            break
        if lighten:
            r, g, b = r * 1.08 + 6, g * 1.08 + 6, b * 1.08 + 6
        else:
            r, g, b = r * 0.92, g * 0.92, b * 0.92
        r, g, b = (max(0, min(255, round(v))) for v in (r, g, b))
    return to_hex(r, g, b)


def lightness(hex_colour: str) -> float:
    """HSL lightness 0..1, used for the brand-colour rules (02-intake section 5)."""
    r, g, b = (v / 255 for v in hex_to_rgb(hex_colour))
    return colorsys.rgb_to_hls(r, g, b)[1]
