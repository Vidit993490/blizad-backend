"""Diversity check: v1 plan choices vs v2 Style DNA for the same briefs.

Run from website-builder/:  api/.venv/Scripts/python.exe design-library-v2/api/demo_diversity.py
Writes design-library-v2/demo/dna-samples.json (used by the renderer demo) and prints a report.
"""
from __future__ import annotations

import itertools
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "api"), str(Path(__file__).resolve().parent)]

from app.pipeline.library import load_library  # noqa: E402
from app.pipeline.schemas import Brief  # noqa: E402
from style_dna import assign_layouts, distance, load_v2, resolve_tokens_v2, sample_dna  # noqa: E402

lib = load_library()
v2 = load_v2(ROOT / "design-library-v2", lib.catalog)


def brief(name, industry, one, energy, luxury, play, tech, trust, tone, hints=(), mode="any"):
    return Brief.model_validate({
        "business_name": name, "one_liner": one, "industry": industry, "audience": "customers", "primary_goal": "sales",
        "primary_cta": "Shop now", "personality": {"energy": energy, "luxury": luxury, "playfulness": play, "tech": tech, "trust": trust},
        "tone_words": list(tone), "mode_preference": mode, "pages": ["home"], "style_hints": list(hints),
    })


# The user's three look-alike sites (re-created briefs) + a spread of other niches.
USER = [
    brief("Cotton Home", "ecommerce_dtc", "Soft cotton bedsheets and loungewear", 2, 3, 2, 1, 3, ["soft", "warm", "honest"]),
    brief("Chennai Wedding Studio", "photo_film", "Cinematic wedding photography in Chennai", 3, 4, 2, 2, 3, ["warm", "cinematic", "romantic"]),
    brief("Aesthetica Shop", "ecommerce_dtc", "On-trend fashion finds, curated", 3, 3, 3, 1, 2, ["stylish", "fresh", "curated"]),
]
OTHERS = [
    brief("Pune Coffee Roasters", "restaurant_bar_cafe", "Small-batch coffee roastery", 3, 3, 3, 1, 3, ["warm", "craft", "friendly"]),
    brief("Raipur PhysioCare", "healthcare_clinic", "Physiotherapy clinic", 2, 2, 1, 2, 5, ["calm", "expert", "kind"]),
    brief("Ledgerly", "saas_b2b", "Bookkeeping software for agencies", 3, 2, 2, 5, 4, ["precise", "modern", "calm"]),
    brief("Volt Gym", "fitness_sports", "Strength gym", 5, 2, 3, 2, 2, ["loud", "intense", "fun"]),
    brief("Brightside Tutors", "education_course", "Maths tutoring for teens", 3, 1, 4, 3, 4, ["friendly", "smart", "encouraging"]),
]
SECTIONS = [{"key": "about", "schema": "ABOUT-01"}, {"key": "collection", "schema": "SERVICES-03"}, {"key": "work", "schema": "WORK-01"},
            {"key": "stats", "schema": "STATS-01"}, {"key": "reviews", "schema": "TESTI-01"}, {"key": "faq", "schema": "FAQ-01"},
            {"key": "cta", "schema": "CTA-02"}]

# v1 behaviour, reproduced from api/.live_out: the archetype fixes nav/hero/footer, the LLM picks the first allowed option.
def v1_choice(b):
    arch = lib.matrix["top3_by_industry"][b.industry][0]
    if b.industry == "photo_film":   # what the user's wedding site actually got
        arch = "G_EDITORIAL_LIGHT"
    a = lib.archetypes[arch]
    return {"style": arch, "palette": a["tokens"]["bg"], "type": "pair0", "nav": a["allowed"]["nav"][0], "hero": a["allowed"]["hero"][0],
            "footer": a["allowed"]["footer"][0], "shape": arch, "texture": arch, "imagery": arch, "em": arch, "mode": a["mode"]}


def mean_pairwise(rows):
    return round(statistics.mean(distance(a, b) for a, b in itertools.combinations(rows, 2)), 3)


def main() -> None:
    report, samples, recent = [], {}, []
    v1_rows = [v1_choice(b) for b in USER]
    for b in USER + OTHERS:
        dna = sample_dna(b, v2, salt="v-1", recent=recent)
        assign_layouts(dna, v2, SECTIONS, recent=recent)
        tokens, notes = resolve_tokens_v2(dna, v2, b)
        recent.append(dna.to_json())
        samples[b.business_name] = {"dna": dna.to_json(), "tokens": tokens, "notes": notes}
        report.append(f"{b.business_name:24} {dna.style:18} {dna.mode:5} {dna.palette:20} {dna.type:24} {dna.nav} {dna.hero} {dna.footer} "
                      f"shape={dna.shape} tex={dna.texture} img={dna.imagery} em={dna.em}\n{'':24} layouts: {' '.join(dna.layouts.values())}")
    print("\n".join(report))
    v2_user = [samples[b.business_name]["dna"] for b in USER]
    print(f"\nUser's 3 sites   v1 mean distance {mean_pairwise(v1_rows)}   v2 mean distance {mean_pairwise(v2_user)}   (0 = identical, 1 = nothing shared)")

    # 30 generations of the SAME brief type (fashion DTC), with anti-repetition memory, vs without memory
    for label, use_memory in (("with memory", True), ("no memory", False)):
        rec, rows = [], []
        for i in range(30):
            b = brief(f"Shop {i}", "ecommerce_dtc", "Fashion store", 3, 3, 3, 1, 2, ["stylish"])
            d = sample_dna(b, v2, salt=f"g{i}", recent=rec[-40:] if use_memory else [])
            assign_layouts(d, v2, SECTIONS, recent=rec[-40:] if use_memory else [])
            rows.append(d.to_json()); rec.append(d.to_json())
        styles = len({r["style"] for r in rows}); heroes = len({r["hero"] for r in rows}); pals = len({r["palette"] for r in rows})
        print(f"30 fashion-DTC sites {label:11}: mean distance {mean_pairwise(rows)}  distinct styles {styles}  heroes {heroes}  palettes {pals}")

    out = ROOT / "design-library-v2" / "demo" / "dna-samples.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(samples, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
