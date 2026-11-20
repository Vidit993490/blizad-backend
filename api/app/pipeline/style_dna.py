"""Style DNA v2: code decides HOW a site looks, the LLM only decides WHAT it says.

Why v1 sites look the same
  * 8 archetypes; an archetype hard-locks bg/fg, 2 font pairs, 3-5 navs/heroes. Bedding, weddings and fashion all map to
    G_EDITORIAL_LIGHT -> same #F3F1EC page, same Inter Tight, NAV-06 + HERO-08 + FOOTER-03 every time.
  * The prompt asks the LLM to "pick with the seed". LLMs do not randomise: at temperature 0.4 the same brief type yields the
    same "best" answer. There is no memory of what was generated before, so nothing pushes away from repeats.

What this module does
  1. score_styles()  - ranks 24 aesthetic families for the brief (personality distance + industry fit + style hints + mode),
                       optionally blended with the LLM's art-direction ranking (P2v2 "style_fit").
  2. sample_dna()    - seeded, weighted draw of one style, then one value per axis (palette, type pair, shape, texture, imagery,
                       emphasis, density, motion, nav, hero, footer) inside that style's ranges, down-weighting anything used by
                       recent generations (anti-repetition). Deterministic for (brief, salt, recent).
  3. assign_layouts() - maps the LLM's content sections (content *schemas*) to concrete layouts that share the schema, with
                       rhythm rules (no two neighbours from the same layout family) and novelty.
  4. resolve_tokens_v2() - turns the DNA into the CSS custom properties the renderer writes verbatim.
  5. reskin()         - new look, same content: re-samples only layouts whose schema matches, so it costs ZERO LLM calls.

Pure python, no I/O except load_v2(). Imports app.pipeline.color so contrast maths matches v1.
"""
from __future__ import annotations

import hashlib
import json
import random
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field, fields
from pathlib import Path
from typing import Any

from app.pipeline.color import contrast, ensure_contrast, lightness, readable_on

AXES = ("palette", "type", "shape", "texture", "imagery", "em", "density", "nav", "hero", "footer")
CAUTIOUS_INDUSTRIES = frozenset({"healthcare_clinic", "legal_consulting", "fintech_finance"})
LOUD_STYLES = frozenset({"neo-brutal", "color-block", "club-zine", "retro-pop", "mega-type", "sport"})
# words users type -> styles they usually mean (applied as a strong boost)
HINTS: dict[str, tuple[str, ...]] = {
    "minimal": ("swiss-grid", "white-cube", "architectural", "quiet-luxe"), "clean": ("swiss-grid", "warm-clinical", "friendly-blob"),
    "luxury": ("quiet-luxe", "black-editorial", "romance"), "elegant": ("quiet-luxe", "romance", "editorial-journal"),
    "premium": ("quiet-luxe", "black-editorial", "dark-glass"), "editorial": ("editorial-journal", "black-editorial"),
    "magazine": ("editorial-journal",), "bold": ("color-block", "mega-type", "neo-brutal", "sport"), "loud": ("color-block", "neo-brutal", "club-zine"),
    "playful": ("retro-pop", "neo-brutal", "friendly-blob", "playful-bauhaus"), "fun": ("retro-pop", "color-block", "friendly-blob"),
    "retro": ("retro-pop", "retro-os", "dot-matrix"), "vintage": ("retro-pop", "organic", "editorial-journal"),
    "brutal": ("neo-brutal",), "brutalist": ("neo-brutal", "terminal"), "raw": ("terminal", "neo-brutal", "club-zine"),
    "futuristic": ("dark-glass", "dot-matrix", "neon-noir"), "tech": ("dark-glass", "terminal", "swiss-grid"),
    "dark": ("dark-glass", "black-editorial", "cinematic", "neon-noir", "club-zine"), "cinematic": ("cinematic",), "video": ("cinematic",),
    "earthy": ("organic",), "natural": ("organic", "warm-clinical"), "organic": ("organic",), "rustic": ("organic",),
    "soft": ("friendly-blob", "warm-clinical", "romance"), "calm": ("friendly-blob", "warm-clinical", "quiet-luxe"),
    "romantic": ("romance",), "wedding": ("romance",), "apple": ("swiss-grid", "dark-glass"), "swiss": ("swiss-grid",),
    "gallery": ("white-cube",), "architecture": ("architectural", "white-cube"), "sporty": ("sport",), "athletic": ("sport",),
    "street": ("club-zine", "neo-brutal"), "nightlife": ("club-zine", "cinematic"), "kids": ("friendly-blob", "retro-pop", "playful-bauhaus"),
}

# niche words in one_liner / sub_industry -> styles that suit that niche (weaker boost than explicit style hints)
NICHE: dict[str, tuple[str, ...]] = {
    "fashion": ("quiet-luxe", "black-editorial", "editorial-journal", "white-cube", "neo-brutal", "color-block"),
    "apparel": ("quiet-luxe", "editorial-journal", "neo-brutal", "swiss-grid"), "streetwear": ("club-zine", "neo-brutal", "mega-type"),
    "jewel": ("quiet-luxe", "black-editorial", "romance"), "bedding": ("quiet-luxe", "organic", "editorial-journal", "warm-clinical"),
    "linen": ("quiet-luxe", "organic", "editorial-journal"), "home": ("quiet-luxe", "organic", "editorial-journal"),
    "furniture": ("architectural", "quiet-luxe", "white-cube"), "skincare": ("quiet-luxe", "friendly-blob", "organic", "swiss-grid"),
    "beauty": ("quiet-luxe", "friendly-blob", "romance", "color-block"), "coffee": ("organic", "retro-pop", "editorial-journal"),
    "bakery": ("organic", "retro-pop", "romance"), "cafe": ("organic", "retro-pop", "cinematic"), "restaurant": ("cinematic", "organic", "quiet-luxe"),
    "bar": ("cinematic", "club-zine", "retro-pop"), "snack": ("retro-pop", "color-block", "neo-brutal"), "food": ("retro-pop", "organic", "color-block"),
    "wedding": ("romance", "quiet-luxe", "cinematic"), "photograph": ("white-cube", "cinematic", "romance"), "film": ("cinematic", "black-editorial"),
    "physio": ("warm-clinical", "friendly-blob"), "clinic": ("warm-clinical", "friendly-blob", "swiss-grid"), "dental": ("warm-clinical", "friendly-blob"),
    "therapy": ("friendly-blob", "warm-clinical"), "law": ("editorial-journal", "swiss-grid", "black-editorial"), "tutor": ("playful-bauhaus", "friendly-blob"),
    "school": ("playful-bauhaus", "friendly-blob", "documentary"), "course": ("playful-bauhaus", "retro-os", "friendly-blob"),
    "gym": ("sport", "color-block", "club-zine"), "yoga": ("friendly-blob", "organic", "quiet-luxe"), "software": ("dark-glass", "swiss-grid", "retro-os"),
    "developer": ("terminal", "dark-glass", "retro-os"), "ai": ("dark-glass", "black-editorial", "playful-bauhaus"), "architect": ("architectural", "white-cube"),
    "hotel": ("quiet-luxe", "cinematic", "romance"), "travel": ("cinematic", "documentary", "quiet-luxe"), "charity": ("documentary",), "nonprofit": ("documentary",),
    "festival": ("club-zine", "mega-type", "color-block"), "music": ("club-zine", "cinematic", "mega-type"), "plumb": ("warm-clinical", "documentary"),
}


# --------------------------------------------------------------------------- library
@dataclass(frozen=True)
class V2Library:
    styles: dict[str, dict[str, Any]]
    restricted: dict[str, list[str]]
    palettes: dict[str, dict[str, Any]]
    typepairs: dict[str, dict[str, Any]]
    presets: dict[str, dict[str, dict[str, str]]]
    catalog: dict[str, dict[str, Any]]          # v1 + v2 merged
    voices: dict[str, str] = field(default_factory=dict)   # style id -> P3 copy voice

    def schema_of(self, entry_id: str) -> str:
        e = self.catalog[entry_id]
        return e.get("schema") or (e["props"][8:].strip() if e["props"].startswith("same as ") else entry_id)

    def layouts_for(self, schema_id: str) -> list[str]:
        return [k for k in self.catalog if self.schema_of(k) == schema_id]


def load_v2(lib_dir: Path, v1_catalog: Mapping[str, Any]) -> V2Library:
    """`lib_dir` holds the v2 json files (api/app/library, copied from design-library-v2/library)."""
    def read(name: str) -> Any:
        return json.loads((lib_dir / name).read_text(encoding="utf-8"))

    styles = read("styles.json")
    catalog = {**v1_catalog, **read("catalog-v2.json")}
    presets = {k: v for k, v in read("presets.json").items() if not k.startswith("_")}
    v2 = V2Library(styles["styles"], styles["restricted_layouts"], read("palettes.json"), read("typepairs.json"), presets, catalog,
                   voices=read("voices.json"))
    _validate(v2)
    return v2


def _validate(v2: V2Library) -> None:
    bad = []
    for sid, s in v2.styles.items():
        for slot in ("nav", "hero", "footer", "body_prefer", "body_avoid"):
            bad += [f"{sid}.{slot}: {i}" for i in s[slot] if i not in v2.catalog]
        for axis in ("shape", "texture", "imagery", "em", "density"):
            bad += [f"{sid}.{axis}: {v}" for v in s[axis] if v not in v2.presets[axis]]
    bad += [f"restricted: {i}" for i in v2.restricted if i not in v2.catalog]
    if bad:
        raise ValueError("style library references unknown ids: " + "; ".join(bad))


# --------------------------------------------------------------------------- scoring
def _personality(brief: Any) -> dict[str, int]:
    p = brief.personality
    return {k: getattr(p, k) for k in ("energy", "luxury", "playfulness", "tech", "trust")}


def score_styles(brief: Any, v2: V2Library, llm_fit: Mapping[str, float] | None = None) -> dict[str, float]:
    """0..~3 per style. `llm_fit` is the art director's {style: 0..1} (optional; code works without it)."""
    me = _personality(brief)
    hints = " ".join(brief.style_hints + brief.tone_words).lower()
    niche = f"{brief.one_liner} {brief.sub_industry} {brief.business_name}".lower()
    out: dict[str, float] = {}
    for sid, s in v2.styles.items():
        dist = sum(abs(me[k] - v) for k, v in s["profile"].items())          # 0..20
        score = 1.0 / (1.0 + dist / 3.0)
        if brief.industry in s["industries"]:
            score += 0.55
        score += sum(0.8 for word, targets in HINTS.items() if word in hints and sid in targets)
        score += min(0.9, sum(0.45 for word, targets in NICHE.items() if word in niche and sid in targets))
        if brief.mode_preference != "any" and brief.mode_preference not in s["modes"]:
            score *= 0.1
        if (brief.industry in CAUTIOUS_INDUSTRIES or me["trust"] >= 4) and sid in LOUD_STYLES:
            score *= 0.15
        if llm_fit:
            score = 0.45 * score + 1.1 * float(llm_fit.get(sid, 0.0))
        out[sid] = round(score, 4)
    return out


# --------------------------------------------------------------------------- sampling
def _rng(*parts: str) -> random.Random:
    return random.Random(int(hashlib.sha256("|".join(parts).encode()).hexdigest()[:16], 16))


def _draw(rng: random.Random, options: Sequence[str], weight: Any) -> str:
    ws = [max(float(weight(o)), 1e-6) for o in options]
    return rng.choices(list(options), weights=ws, k=1)[0]


def _counts(recent: Iterable[Mapping[str, Any]]) -> dict[str, Counter[str]]:
    c: dict[str, Counter[str]] = {a: Counter() for a in ("style", *AXES)}
    for d in recent:
        for axis, counter in c.items():
            if d.get(axis):
                counter[d[axis]] += 1
    return c


def _novel(counter: Counter[str], value: str, strength: float = 1.0) -> float:
    return 1.0 / (1.0 + strength * counter[value])


@dataclass
class DNA:
    style: str
    mode: str
    palette: str
    type: str
    shape: str
    texture: str
    imagery: str
    em: str
    density: str
    motion: int
    nav: str
    hero: str
    footer: str
    salt: str
    layouts: dict[str, str] = field(default_factory=dict)
    shortlist: list[tuple[str, float]] = field(default_factory=list)

    def to_json(self) -> dict[str, Any]:
        d = dict(self.__dict__)
        d["version"] = 2
        return d

    @classmethod
    def from_json(cls, data: Mapping[str, Any]) -> DNA:
        """Inverse of to_json (plan.style as stored in wb_versions): drops the format marker and restores tuples."""
        known = {f.name for f in fields(cls)}
        d = {k: v for k, v in data.items() if k in known}
        d["shortlist"] = [(str(s), float(sc)) for s, sc in d.get("shortlist") or []]
        d["layouts"] = dict(d.get("layouts") or {})
        return cls(**d)


def _allowed(v2: V2Library, entry_id: str, style: str) -> bool:
    return style in v2.restricted.get(entry_id, [style])


def sample_dna(
    brief: Any, v2: V2Library, *, salt: str = "", recent: Sequence[Mapping[str, Any]] = (), llm_fit: Mapping[str, float] | None = None,
    top_k: int = 5, force_style: str | None = None,
) -> DNA:
    rng = _rng(brief.business_name, brief.industry, salt)
    seen = _counts(recent)
    scores = score_styles(brief, v2, llm_fit)
    ranked = sorted(scores.items(), key=lambda kv: -kv[1])
    # only styles that genuinely fit compete: within 70% of the best score (novelty may reorder them, never drag in a misfit)
    shortlist = [(sid, sc) for sid, sc in ranked[:top_k] if sc >= 0.7 * ranked[0][1]]
    style_id = force_style or _draw(rng, [s for s, _ in shortlist], lambda s: (scores[s] ** 4) * _novel(seen["style"], s, 1.5))
    s = v2.styles[style_id]

    mode = brief.mode_preference if brief.mode_preference in s["modes"] else _draw(rng, s["modes"], lambda m: 3 if m == s["modes"][0] else 1)
    pals = [k for k, p in v2.palettes.items() if p["mode"] == mode and set(p["tags"]) & set(s["palette_tags"])] or \
           [k for k, p in v2.palettes.items() if p["mode"] == mode]
    types = [k for k, t in v2.typepairs.items() if set(t["voices"]) & set(s["type_voices"])]
    def pick(axis: str, opts: Sequence[str], strength: float = 1.0) -> str:
        return _draw(rng, opts, lambda o: _novel(seen[axis], o, strength))

    heroes = [h for h in s["hero"] if _allowed(v2, h, style_id) and (h != "HERO-02" or brief.assets.video or style_id == "cinematic")]
    navs = [n for n in s["nav"] if _allowed(v2, n, style_id) and not (n == "NAV-02" and len(brief.pages) == 1)] or s["nav"]
    lo, hi = s["motion"]
    motion = rng.randint(lo, hi)
    if brief.industry in CAUTIOUS_INDUSTRIES or brief.personality.trust == 5:
        motion = min(motion, 1)
    elif brief.personality.trust == 4:
        motion = min(motion, 2)

    return DNA(
        style=style_id, mode=mode, palette=pick("palette", pals, 2.0), type=pick("type", types, 2.0),
        shape=pick("shape", s["shape"]), texture=pick("texture", s["texture"]), imagery=pick("imagery", s["imagery"]),
        em=pick("em", s["em"]), density=pick("density", s["density"]), motion=motion,
        nav=pick("nav", navs, 1.5), hero=pick("hero", heroes or s["hero"], 1.5),
        footer=pick("footer", [f for f in s["footer"] if _allowed(v2, f, style_id)] or s["footer"], 1.5),
        salt=salt, shortlist=shortlist,
    )


# --------------------------------------------------------------------------- body layouts
def assign_layouts(
    dna: DNA, v2: V2Library, sections: Sequence[Mapping[str, str]], *, recent: Sequence[Mapping[str, Any]] = (),
) -> dict[str, str]:
    """sections: [{key, schema}] in page order (hero excluded). Returns {key: layout id}. Mutates dna.layouts.

    Each section gets a weighted-random preference order over the layouts that share its schema; a small depth-first search
    then takes the first assignment in which no two neighbours (hero included) come from the same layout family."""
    s = v2.styles[dna.style]
    rng = _rng(dna.salt, dna.style, dna.palette, "layouts")
    used = Counter(lid for d in recent for lid in (d.get("layouts") or {}).values())

    def weight(lid: str) -> float:
        score = 3.0 if lid in s["body_prefer"] else 1.0
        score *= 1.3 if v2.catalog[lid].get("v2") else 1.0
        return score * _novel(used, lid, 0.5)

    orders: list[list[str]] = []
    for sec in sections:
        opts = [lid for lid in v2.layouts_for(sec["schema"]) if _allowed(v2, lid, dna.style) and lid not in s["body_avoid"]] or [sec["schema"]]
        # weighted shuffle (Efraimidis-Spirakis): sort by u^(1/w)
        orders.append(sorted(opts, key=lambda lid: -(rng.random() ** (1.0 / weight(lid)))))

    def fam(lid: str) -> str:
        family: str = v2.catalog[lid]["family"]
        return family
    chosen: list[str] = []

    def dfs(i: int, prev: str) -> bool:
        if i == len(orders):
            return True
        for lid in orders[i]:
            if fam(lid) != prev:
                chosen.append(lid)
                if dfs(i + 1, fam(lid)):
                    return True
                chosen.pop()
        return False

    if not dfs(0, fam(dna.hero)):               # impossible (e.g. two single-option grids in a row): best effort
        chosen = [o[0] for o in orders]
    out = {sec["key"]: lid for sec, lid in zip(sections, chosen)}
    dna.layouts = out
    return out


def reskin(dna: DNA, v2: V2Library, brief: Any, sections: Sequence[Mapping[str, str]], *, salt: str, recent: Sequence[Mapping[str, Any]] = ()) -> DNA:
    """New look for the SAME content. Hero/nav/footer must keep their content schema, so no LLM call is needed."""
    hero_schema = v2.schema_of(dna.hero)
    for attempt in range(12):
        new = sample_dna(brief, v2, salt=f"{salt}:{attempt}", recent=[*recent, dna.to_json()])
        if v2.schema_of(new.hero) == hero_schema:
            break
    else:  # keep a compatible hero from the new style's family of layouts
        new.hero = dna.hero
    assign_layouts(new, v2, sections, recent=[*recent, dna.to_json()])
    return new


# --------------------------------------------------------------------------- tokens
VERY_DARK, VERY_LIGHT = 0.25, 0.85


def resolve_tokens_v2(dna: DNA, v2: V2Library, brief: Any) -> tuple[dict[str, str], list[str]]:
    notes: list[str] = []
    tokens: dict[str, str] = dict(v2.palettes[dna.palette]["tokens"])
    for axis in ("shape", "texture", "imagery", "em", "density"):
        tokens.update(v2.presets[axis][getattr(dna, axis)])
    tokens.update(v2.typepairs[dna.type]["tokens"])
    # brand colours (02-intake §5 rule kept from v1)
    if brief.brand_colors:
        first = brief.brand_colors[0]
        on_dark = lightness(tokens["bg"]) < 0.5
        if (on_dark and lightness(first) < VERY_DARK) or (not on_dark and lightness(first) > VERY_LIGHT):
            tokens["accent-2"] = first
            notes.append("brand colour unusable as CTA on this background: used as accent-2")
        else:
            tokens["accent"] = first
            if len(brief.brand_colors) > 1:
                tokens["accent-2"] = brief.brand_colors[1]
    if contrast(tokens["accent"], tokens["bg"]) < 3.0:
        fixed = ensure_contrast(tokens["accent"], tokens["bg"], 3.0)
        notes.append(f"accent {tokens['accent']} lacked contrast; adjusted to {fixed}")
        tokens["accent"] = fixed
    if contrast(tokens["accent-fg"], tokens["accent"]) < 4.5:
        tokens["accent-fg"] = readable_on(tokens["accent"])
    tokens["body-size"] = "17px" if brief.industry in CAUTIOUS_INDUSTRIES or brief.personality.trust >= 4 else "16px"
    # serif-italic emphasis needs a serif: the type pair's serif is exposed as --ff-serif by the renderer (layout.js patch)
    return tokens, notes


# --------------------------------------------------------------------------- diversity metric
WEIGHTS = {"style": 3, "palette": 2, "type": 2, "hero": 2, "nav": 1, "footer": 1, "shape": 1, "texture": 0.5, "imagery": 0.5, "em": 0.5, "mode": 1}


def distance(a: Mapping[str, Any], b: Mapping[str, Any]) -> float:
    """0 = identical look, 1 = nothing shared. Body layouts count as one more weight-2 axis (share of keys that differ)."""
    total = sum(WEIGHTS.values()) + 2
    diff = sum(w for k, w in WEIGHTS.items() if a.get(k) != b.get(k))
    la, lb = a.get("layouts") or {}, b.get("layouts") or {}
    lay_a, lay_b = set(la.values()), set(lb.values())
    if lay_a or lay_b:
        diff += 2 * (1 - len(lay_a & lay_b) / max(1, len(lay_a | lay_b)))
    return round(diff / total, 3)
