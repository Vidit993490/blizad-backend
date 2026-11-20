"""Builds design-library-v2/library/{palettes,typepairs,styles}.json from the research data.

Run from website-builder/:   api/.venv/Scripts/python.exe design-library-v2/tools/build_library_v2.py
(uses api/app/pipeline/color.py so contrast maths is identical to the pipeline).
Every palette is contrast-checked: fg>=7, fg_muted>=4.5 on bg AND bg_elev, accent_fg>=4.5 on accent. Failing values are fixed and reported.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "api"))
from app.pipeline.color import contrast, ensure_contrast, readable_on  # noqa: E402

LIB = ROOT / "design-library-v2" / "library"

# ---------------------------------------------------------------- palettes
MOOD = {  # palette id -> mood tags used by styles.json "palette_tags"
    "terracotta-clay": ["terracotta", "kraft", "sand"], "sage-olive": ["sage", "forest"], "butter-pop": ["butter", "candy", "acid-light"],
    "cobalt-swiss": ["cobalt", "mono", "signal-red"], "pastel-lavender": ["pastel"], "ocean-teal": ["ocean", "clinical", "sky"],
    "candy-pink": ["candy", "blush", "acid-light"], "newsprint": ["newsprint", "signal-red", "stone"], "kraft-paper": ["kraft"],
    "forest-light": ["forest", "sage"], "sunset-peach": ["citrus", "terracotta"], "monochrome-paper": ["mono", "clinical"],
    "mint-fresh": ["clinical", "pastel"], "sky-clinic": ["clinical", "sky", "ocean"], "tangerine-cream": ["citrus", "butter", "kraft"],
    "rose-blush": ["blush", "oxblood"], "ivory-gold": ["linen", "navy-gold", "sand"], "bauhaus-primary": ["bauhaus", "signal-red"],
    "lilac-lemon": ["pastel", "bauhaus", "acid-light"], "denim-chalk": ["cobalt", "clinical", "stone"], "matcha-cream": ["sage", "linen"],
    "coral-reef": ["citrus", "blush"], "steel-industrial": ["stone", "mono", "signal-red"], "plum-wine-light": ["oxblood", "blush"],
    "acid-lime-black": ["acid", "neon"], "oxblood-luxury": ["oxblood", "navy-gold"], "midnight-gold": ["navy-gold", "midnight"],
    "forest-night": ["forest"], "neon-violet": ["neon", "midnight"], "terminal-green": ["acid", "forest"], "ink-vermilion": ["signal-red", "mono"],
    "deep-ocean": ["ocean", "midnight"], "sunset-gradient": ["citrus", "neon"], "mono-dark": ["mono"], "graphite-orange": ["citrus", "mono"],
    "espresso": ["kraft", "terracotta"], "emerald-luxe": ["navy-gold", "forest"], "plum-night": ["blush", "neon"],
    "electric-blue-dark": ["cobalt", "midnight"], "blood-orange-noir": ["signal-red", "citrus"], "slate-mint": ["clinical", "midnight"],
    "charcoal-cream": ["stone", "sand"], "cyber-magenta": ["neon", "candy"], "moss-dark": ["sage", "forest"],
    "royal-purple-gold": ["navy-gold", "bauhaus"], "rust-night": ["terracotta"], "arctic-night": ["sky", "midnight"], "ruby-black": ["signal-red", "oxblood"],
    # palettes sampled from the researched sites (see 03-RESEARCH.md)
    "sand-aman": ["sand", "stone", "linen"], "stone-kinfolk": ["stone", "sage", "newsprint"], "swiss-red": ["mono", "signal-red"],
    "gumroad-cream": ["candy", "butter", "acid-light"], "fishwife-sky": ["sky", "butter"], "graza-olive": ["citrus", "sage", "forest"],
    "parsley-sage": ["sage", "clinical"], "headspace-blush": ["blush", "pastel", "sky"], "charity-yellow": ["butter", "newsprint", "stone"],
    "brilliant-night": ["bauhaus", "midnight", "candy"], "oxide-teal": ["acid", "midnight", "forest"], "raycast-coral": ["midnight", "neon"],
    "resend-mint": ["mono", "acid"], "posthog-paper": ["kraft", "citrus"], "nts-noir": ["neon", "signal-red"],
    "dazed-neon": ["acid-light", "mono", "neon"], "nothing-red": ["mono", "signal-red"], "oatly-blue": ["sky", "candy", "signal-red"],
}


def _mix(a: str, b: str, t: float) -> str:
    ah, bh = a.lstrip("#"), b.lstrip("#")
    out = [round(int(ah[i:i + 2], 16) * (1 - t) + int(bh[i:i + 2], 16) * t) for i in (0, 2, 4)]
    return "#" + "".join(f"{v:02X}" for v in out)


def build_palettes() -> dict:
    src = json.loads((LIB / "_src_palettes.json").read_text(encoding="utf-8"))
    out, fixes = {}, []
    for p in src:
        pid = p["id"]
        if contrast(p["fg"], p["bg"]) < 7:
            p["fg"] = ensure_contrast(p["fg"], p["bg"], 7); fixes.append(f"{pid}: fg")
        for surf in ("bg", "bg_elev"):
            if contrast(p["fg_muted"], p[surf]) < 4.5:
                p["fg_muted"] = ensure_contrast(p["fg_muted"], p[surf], 4.6); fixes.append(f"{pid}: fg_muted on {surf}")
        if contrast(p["accent_fg"], p["accent"]) < 4.5:
            p["accent_fg"] = readable_on(p["accent"]); fixes.append(f"{pid}: accent_fg")
        dark = p["mode"] == "dark"
        out[pid] = {
            "mode": p["mode"], "tags": MOOD[pid],
            "tokens": {
                "bg": p["bg"], "bg-elev": p["bg_elev"], "bg-elev-2": _mix(p["bg_elev"], p["fg"], 0.06),
                "fg": p["fg"], "fg-muted": p["fg_muted"], "fg-subtle": _mix(p["fg_muted"], p["bg"], 0.25),
                "accent": p["accent"], "accent-fg": p["accent_fg"], "accent-2": p["accent_2"],
                # inverse surface = the palette's own fg/bg swapped (one "moment" section per page)
                "inv-bg": p["fg"], "inv-fg": p["bg"], "inv-muted": _mix(p["bg"], p["fg"], 0.35), "inv-elev": _mix(p["fg"], p["bg"], 0.08 if dark else 0.1),
            },
        }
    untagged = [k for k in MOOD if k not in out]
    assert not untagged, untagged
    print(f"palettes: {len(out)}  ({sum(v['mode'] == 'light' for v in out.values())} light)  contrast fixes: {fixes or 'none'}")
    return out


# ---------------------------------------------------------------- type pairs
# (id, display, display_pkg, body, body_pkg, mono, mono_pkg, voices, display_weight, tracking_em, leading, uppercase)
V, S = "@fontsource-variable/", "@fontsource/"
PAIRS = [
    ("fraunces-instrument", "Fraunces", V + "fraunces", "Instrument Sans", V + "instrument-sans", "DM Mono", S + "dm-mono", ["soft-serif"], 600, -0.02, 1.02, False),
    ("playfair-hanken", "Playfair Display", V + "playfair-display", "Hanken Grotesk", V + "hanken-grotesk", "IBM Plex Mono", S + "ibm-plex-mono", ["didone"], 600, -0.015, 1.04, False),
    ("bodoni-figtree", "Bodoni Moda", V + "bodoni-moda", "Figtree", V + "figtree", "DM Mono", S + "dm-mono", ["didone"], 500, -0.02, 1.0, False),
    ("dmserif-onest", "DM Serif Display", S + "dm-serif-display", "Onest", V + "onest", "DM Mono", S + "dm-mono", ["soft-serif", "didone"], 400, -0.01, 1.04, False),
    ("gloock-schibsted", "Gloock", S + "gloock", "Schibsted Grotesk", V + "schibsted-grotesk", "IBM Plex Mono", S + "ibm-plex-mono", ["book-serif", "soft-serif"], 400, -0.015, 1.04, False),
    ("youngserif-albert", "Young Serif", S + "young-serif", "Albert Sans", V + "albert-sans", "DM Mono", S + "dm-mono", ["soft-serif", "book-serif"], 400, -0.01, 1.08, False),
    ("newsreader-publicsans", "Newsreader", V + "newsreader", "Public Sans", V + "public-sans", "IBM Plex Mono", S + "ibm-plex-mono", ["book-serif"], 500, -0.015, 1.06, False),
    ("cormorant-chivo", "Cormorant", V + "cormorant", "Chivo", V + "chivo", "DM Mono", S + "dm-mono", ["didone", "soft-serif"], 500, -0.01, 0.98, False),
    ("instrumentserif-geist", "Instrument Serif", S + "instrument-serif", "Geist", V + "geist", "Geist Mono", V + "geist-mono", ["soft-serif", "didone"], 400, -0.02, 0.98, False),
    ("italiana-tenor", "Italiana", S + "italiana", "Tenor Sans", S + "tenor-sans", "DM Mono", S + "dm-mono", ["didone"], 400, 0.06, 1.1, True),
    ("cinzel-spectral", "Cinzel", V + "cinzel", "Spectral", S + "spectral", "DM Mono", S + "dm-mono", ["book-serif"], 600, 0.05, 1.12, True),
    ("abril-hanken", "Abril Fatface", S + "abril-fatface", "Hanken Grotesk", V + "hanken-grotesk", "DM Mono", S + "dm-mono", ["didone"], 400, -0.01, 1.0, False),
    ("cormorantgaramond-manrope", "Cormorant Garamond", V + "cormorant-garamond", "Manrope", V + "manrope", "DM Mono", S + "dm-mono", ["didone", "soft-serif"], 500, -0.01, 0.98, False),
    ("bricolage-hanken", "Bricolage Grotesque", V + "bricolage-grotesque", "Hanken Grotesk", V + "hanken-grotesk", "Martian Mono", V + "martian-mono", ["quirky", "grotesk"], 700, -0.03, 0.96, False),
    ("familjen-instrument", "Familjen Grotesk", V + "familjen-grotesk", "Instrument Sans", V + "instrument-sans", "IBM Plex Mono", S + "ibm-plex-mono", ["quirky", "grotesk"], 600, -0.025, 1.0, False),
    ("darker-instrument", "Darker Grotesque", V + "darker-grotesque", "Instrument Sans", V + "instrument-sans", "DM Mono", S + "dm-mono", ["quirky", "grotesk"], 800, -0.03, 0.92, False),
    ("schibsted-onest", "Schibsted Grotesk", V + "schibsted-grotesk", "Onest", V + "onest", "Geist Mono", V + "geist-mono", ["neo-grotesk", "grotesk"], 800, -0.035, 1.0, False),
    ("geist-geist", "Geist", V + "geist", "Geist", V + "geist", "Geist Mono", V + "geist-mono", ["neo-grotesk"], 600, -0.04, 0.98, False),
    ("intertight-inter", "Inter Tight", V + "inter-tight", "Inter", V + "inter", "JetBrains Mono", V + "jetbrains-mono", ["neo-grotesk"], 500, -0.045, 0.95, False),
    ("spacegrotesk-inter", "Space Grotesk", V + "space-grotesk", "Inter", V + "inter", "JetBrains Mono", V + "jetbrains-mono", ["grotesk"], 600, -0.04, 0.96, False),
    ("archivoblack-inter", "Archivo Black", S + "archivo-black", "Inter", V + "inter", "JetBrains Mono", V + "jetbrains-mono", ["grotesk", "wide"], 400, -0.03, 0.92, False),
    ("redhat-inter", "Red Hat Display", V + "red-hat-display", "Inter", V + "inter", "JetBrains Mono", V + "jetbrains-mono", ["geometric", "neo-grotesk"], 800, -0.025, 1.02, False),
    ("jakarta-figtree", "Plus Jakarta Sans", V + "plus-jakarta-sans", "Figtree", V + "figtree", "Geist Mono", V + "geist-mono", ["geometric", "humanist"], 800, -0.035, 1.02, False),
    ("outfit-dmsans", "Outfit", V + "outfit", "DM Sans", V + "dm-sans", "JetBrains Mono", V + "jetbrains-mono", ["geometric"], 700, -0.03, 1.0, False),
    ("sora-inter", "Sora", V + "sora", "Inter", V + "inter", "Geist Mono", V + "geist-mono", ["geometric"], 600, -0.035, 1.0, False),
    ("figtree-literata", "Figtree", V + "figtree", "Literata", V + "literata", "DM Mono", S + "dm-mono", ["humanist"], 700, -0.03, 1.04, False),
    ("fredoka-nunito", "Fredoka", V + "fredoka", "Nunito", V + "nunito", "DM Mono", S + "dm-mono", ["rounded"], 600, -0.02, 1.02, False),
    ("baloo-figtree", "Baloo 2", V + "baloo-2", "Figtree", V + "figtree", "DM Mono", S + "dm-mono", ["rounded", "humanist"], 700, -0.02, 1.0, False),
    ("quicksand-dmsans", "Quicksand", V + "quicksand", "DM Sans", V + "dm-sans", "DM Mono", S + "dm-mono", ["rounded"], 700, -0.02, 1.04, False),
    ("bigshoulders-barlow", "Big Shoulders Display", V + "big-shoulders-display", "Barlow Condensed", S + "barlow-condensed", "JetBrains Mono", V + "jetbrains-mono", ["condensed"], 800, 0.0, 0.88, True),
    ("bebas-worksans", "Bebas Neue", S + "bebas-neue", "Work Sans", V + "work-sans", "Space Mono", S + "space-mono", ["condensed"], 400, 0.01, 0.9, True),
    ("oswald-hanken", "Oswald", V + "oswald", "Hanken Grotesk", V + "hanken-grotesk", "IBM Plex Mono", S + "ibm-plex-mono", ["condensed"], 600, 0.0, 0.98, True),
    ("anton-inter", "Anton", S + "anton", "Inter", V + "inter", "JetBrains Mono", V + "jetbrains-mono", ["condensed"], 400, 0.0, 0.9, True),
    ("fjalla-archivonarrow", "Fjalla One", S + "fjalla-one", "Archivo Narrow", V + "archivo-narrow", "IBM Plex Mono", S + "ibm-plex-mono", ["condensed"], 400, 0.01, 0.98, True),
    ("antonio-dmsans", "Antonio", V + "antonio", "DM Sans", V + "dm-sans", "DM Mono", S + "dm-mono", ["condensed"], 700, -0.01, 0.9, True),
    ("unbounded-onest", "Unbounded", V + "unbounded", "Onest", V + "onest", "Martian Mono", V + "martian-mono", ["wide"], 600, -0.03, 1.0, False),
    ("syne-dmsans", "Syne", V + "syne", "DM Sans", V + "dm-sans", "Space Mono", S + "space-mono", ["wide", "quirky"], 700, -0.02, 1.0, False),
    ("dela-hanken", "Dela Gothic One", S + "dela-gothic-one", "Hanken Grotesk", V + "hanken-grotesk", "DM Mono", S + "dm-mono", ["quirky", "wide"], 400, -0.01, 1.04, False),
    ("bungee-worksans", "Bungee", S + "bungee", "Work Sans", V + "work-sans", "Space Mono", S + "space-mono", ["quirky", "wide"], 400, 0.0, 1.0, True),
    ("shrikhand-nunito", "Shrikhand", S + "shrikhand", "Nunito", V + "nunito", "DM Mono", S + "dm-mono", ["quirky", "rounded"], 400, -0.01, 1.08, False),
    ("climate-spacegrotesk", "Climate Crisis", V + "climate-crisis", "Space Grotesk", V + "space-grotesk", "Space Mono", S + "space-mono", ["quirky"], 400, 0.0, 0.95, True),
    ("spacemono-plex", "Space Mono", S + "space-mono", "IBM Plex Sans", V + "ibm-plex-sans", "IBM Plex Mono", S + "ibm-plex-mono", ["mono"], 700, -0.02, 1.08, False),
    ("martian-plexsans", "Martian Mono", V + "martian-mono", "IBM Plex Sans", V + "ibm-plex-sans", "Martian Mono", V + "martian-mono", ["mono", "wide"], 600, -0.03, 1.08, False),
    ("vt323-plex", "VT323", S + "vt323", "IBM Plex Mono", S + "ibm-plex-mono", "IBM Plex Mono", S + "ibm-plex-mono", ["pixel", "mono"], 400, 0.0, 0.95, False),
    ("silkscreen-space", "Silkscreen", S + "silkscreen", "Space Grotesk", V + "space-grotesk", "Space Mono", S + "space-mono", ["pixel"], 400, 0.02, 1.15, True),
    ("zilla-epilogue", "Zilla Slab", S + "zilla-slab", "Epilogue", V + "epilogue", "IBM Plex Mono", S + "ibm-plex-mono", ["slab"], 700, -0.005, 1.06, False),
    ("caveat-literata", "Caveat", V + "caveat", "Literata", V + "literata", "DM Mono", S + "dm-mono", ["script"], 700, 0.0, 1.05, False),
    ("pirata-lora", "Pirata One", S + "pirata-one", "Lora", V + "lora", "DM Mono", S + "dm-mono", ["quirky", "script"], 400, 0.01, 1.04, False),
]


def build_typepairs() -> dict:
    out = {}
    for (pid, d, dp, b, bp, m, mp, voices, w, tr, ld, up) in PAIRS:
        out[pid] = {
            "voices": voices,
            "display": {"family": d, "pkg": dp, "weights": [str(w)] if dp.startswith(S) and w != 400 else ["400"] if dp.startswith(S) else []},
            "body": {"family": b, "pkg": bp}, "mono": {"family": m, "pkg": mp},
            # serif used for *emphasis* (serif-italic em style) when the display face is not a serif
            "serif": {"family": "Instrument Serif", "pkg": S + "instrument-serif"},
            "tokens": {"display-weight": str(w), "tracking-display": f"{tr}em", "leading-display": str(ld), "display-case": "uppercase" if up else "none"},
        }
    pkgs = sorted({p for t in out.values() for p in (t["display"]["pkg"], t["body"]["pkg"], t["mono"]["pkg"], t["serif"]["pkg"])})
    (LIB / "font-packages.txt").write_text("\n".join(pkgs) + "\n", encoding="utf-8")
    print(f"type pairs: {len(out)}  font packages: {len(pkgs)}")
    return out


def main() -> None:
    palettes = build_palettes()
    types = build_typepairs()
    styles = json.loads((LIB / "styles.json").read_text(encoding="utf-8"))["styles"]
    # integrity: every style axis must resolve to >= 2 palettes in a style mode and >= 2 type pairs
    for sid, s in styles.items():
        pals = [k for k, p in palettes.items() if p["mode"] in s["modes"] and set(p["tags"]) & set(s["palette_tags"])]
        tps = [k for k, t in types.items() if set(t["voices"]) & set(s["type_voices"])]
        assert len(pals) >= 2, (sid, "palettes", pals)
        assert len(tps) >= 2, (sid, "typepairs", tps)
    (LIB / "palettes.json").write_text(json.dumps(palettes, indent=1), encoding="utf-8")
    (LIB / "typepairs.json").write_text(json.dumps(types, indent=1), encoding="utf-8")
    combos = sum(
        len([k for k, p in palettes.items() if p["mode"] in s["modes"] and set(p["tags"]) & set(s["palette_tags"])])
        * len([k for k, t in types.items() if set(t["voices"]) & set(s["type_voices"])])
        * len(s["shape"]) * len(s["texture"]) * len(s["imagery"]) * len(s["em"]) * len(s["nav"]) * len(s["hero"]) * len(s["footer"])
        for s in styles.values()
    )
    print(f"styles: {len(styles)}  distinct chrome+token combinations (before body layouts): {combos:,}")


if __name__ == "__main__":
    main()
