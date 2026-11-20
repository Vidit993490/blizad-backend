"""Renders the user's 3 look-alike businesses with their v2 Style DNA, using the real registry (v1 + v2 components).

Usage:  python build_demo.py <renderer-copy-dir>
Reads design-library-v2/demo/dna-samples.json (from api/demo_diversity.py); writes <renderer>/demo/<slug>/{index.html, entry.tsx,
content.json, tokens.css, fonts.css}. Then `npx vite build demo/<slug>` or serve <renderer> with `npx vite` and open /demo/<slug>/.
"""
import json
import sys
from pathlib import Path

V2 = Path(__file__).resolve().parents[1]
R = Path(sys.argv[1])
dna = json.loads((V2 / "demo" / "dna-samples.json").read_text(encoding="utf-8"))
types = json.loads((V2 / "library" / "typepairs.json").read_text(encoding="utf-8"))
stock = sorted(p.name for p in (R / "stock").glob("*.webp"))
img = lambda prefix, i=0, alt="": {"src": f"/stock/{[s for s in stock if s.startswith(prefix)][i % len([s for s in stock if s.startswith(prefix)])]}", "alt": alt or prefix, "sample": True}  # noqa: E731
cta = lambda label, href="#contact": {"label": label, "href": href}  # noqa: E731

SITES = {
    "Cotton Home": dict(slug="cotton-home", pre=["linen2", "linen", "living"], brand="Cotton Home",
        eyebrow="Bedding & loungewear · Jaipur", headline="Sleep in something *honest*.", lead="Long-staple cotton, woven slowly and washed soft. Bedsheets and loungewear that get better every wash.",
        hero_cta="Shop bedding", links=["Bedsheets", "Loungewear", "Our cotton", "Journal"],
        about="We started with one question: why do good sheets feel *worse* after a month? Cotton Home works with two family mills in Rajasthan, uses long-staple cotton only, and stone-washes every piece so it arrives soft and stays that way.",
        coll=[("Percale sheets", "Crisp · cool · from ₹3,400"), ("Sateen sheets", "Smooth · warm · from ₹3,900"), ("Lounge sets", "Wear-all-day cotton"), ("Throws & quilts", "Hand-quilted in Bagru")],
        stats=[(400, "", "", "thread count, no tricks"), (2, "", "", "family mills"), (30, "", "-night", "trial on every set"), (12, "", "k", "beds made happier")]),
    "Chennai Wedding Studio": dict(slug="chennai-wedding", pre=["wedding-silhouette", "wedding-details", "wedding-decor"], brand="Chennai Wedding Studio",
        eyebrow="Wedding films & photographs · Chennai", headline="Your day, told *warmly*.", lead="Candid photographs and cinematic films for weddings across Tamil Nadu — quiet when it matters, everywhere when it counts.",
        hero_cta="Check our dates", links=["Weddings", "Films", "Stories", "About"],
        about="We are a team of six who still get nervous before every wedding. We light softly, direct gently and spend the day noticing — the *glance* during the muhurtham, the grandmother's laugh, the quiet after.",
        coll=[("Wedding day", "Photo + film · from ₹1.8L"), ("Pre-wedding", "Half-day shoot, two looks"), ("Reception film", "Highlights in 72 hours"), ("Albums", "Hand-bound, lay-flat")],
        stats=[(240, "", "+", "weddings since 2016"), (6, "", "", "photographers & filmmakers"), (72, "", "h", "to your highlight film"), (4.9, "", "", "average review", 1)]),
    "Aesthetica Shop": dict(slug="aesthetica", pre=["fashion", "moodboard", "living"], brand="Aesthetica",
        eyebrow="New drop · Friday 7pm", headline="Fits that *talk back*.", lead="Small-batch fashion picked by people who actually wear it. New pieces every Friday, gone by Sunday.",
        hero_cta="Shop the drop", links=["New in", "Tops", "Bottoms", "Accessories"],
        about="No algorithm picks our racks. Three stylists in Bengaluru buy small runs from indie labels, shoot them on real people and drop them every Friday. When it's gone, it's *gone*.",
        coll=[("New in", "42 pieces this week"), ("Co-ord sets", "Matching, never boring"), ("Denim edit", "Wide, straight, cropped"), ("Accessories", "Bags, belts, silver")],
        stats=[(42, "", "", "new pieces every Friday"), (18, "", "", "indie labels"), (48, "", "h", "average sell-out"), (95, "", "%", "keep what they buy")]),
}


def fonts_for(type_id):
    t = types[type_id]
    imports, css = [], []
    for role in ("display", "body", "mono", "serif"):
        f = t[role]
        if f["pkg"].startswith("@fontsource-variable/"):
            imports.append(f'import "{f["pkg"]}";'); fam = f'{f["family"]} Variable'
        else:
            ws = sorted(set(["400", *t["display"]["weights"]])) if role == "display" else ["400"]
            for w in ws:
                if (R / "node_modules" / f["pkg"] / f"{w}.css").exists():
                    imports.append(f'import "{f["pkg"]}/{w}.css";')
            if role == "serif" and (R / "node_modules" / f["pkg"] / "400-italic.css").exists():
                imports.append(f'import "{f["pkg"]}/400-italic.css";')
            fam = f["family"]
        css.append(f'  --ff-{role}: "{fam}";')
    return "\n".join(dict.fromkeys(imports)), ":root {\n" + "\n".join(css) + "\n}\n"


def content_for(name, d, layouts):
    p = d["pre"]
    hero_schema_05 = {"eyebrow": d["eyebrow"], "headline": d["headline"], "lead": d["lead"], "primary": cta(d["hero_cta"]), "secondary": cta("Our story", "#about"),
                      "image": img(p[0], 0, d["brand"]), "badge_text": f"{d['brand']} • EST 2016 • ", "ticker": [c[0] for c in d["coll"]]}
    hero_schema_01 = {"eyebrow": d["eyebrow"], "headline": d["headline"], "lead": d["lead"], "primary": cta(d["hero_cta"]), "secondary": cta("Our story", "#about"),
                      "proof": {"rating": "4.9", "label": "from 2,300+ happy customers"}}
    return {
        "nav": {"brand": d["brand"], "links": [{"label": l, "href": f"#{l.lower().replace(' ', '-')}"} for l in d["links"]], "cta": cta(d["hero_cta"]),
                "announcement": {"text": "Free shipping across India over ₹2,000", "linkLabel": "Details", "href": "#"},
                "meta": {"location": "Made in India", "status": "Taking orders", "email": "hello@example.com"}},
        "hero": hero_schema_01 if layouts["hero_schema"] == "HERO-01" else hero_schema_05,
        "about": {"eyebrow": "Our story", "text": d["about"], "cta": cta("Read more", "#")},
        "collection": {"eyebrow": "Collections", "headline": "Start *here*.", "items": [{"title": t, "meta": m, "href": "#", "image": img(p[i % len(p)], i, t)} for i, (t, m) in enumerate(d["coll"])]},
        "work": {"eyebrow": "Lately", "headline": "Recent *favourites*.", "cta": cta("See all", "#"),
                 "items": [{"title": t, "client": d["brand"], "tags": ["New"], "metric": m, "image": img(p[(i + 1) % len(p)], i + 2, t), "href": "#"} for i, (t, m) in enumerate(d["coll"])]},
        "stats": {"eyebrow": "In numbers", "items": [{"value": s[0], "prefix": s[1], "suffix": s[2], "label": s[3], **({"decimals": s[4]} if len(s) > 4 else {}), "sample": True} for s in d["stats"]]},
        "reviews": {"eyebrow": "Kind words", "items": [
            {"quote": "Honestly the softest thing in our house. We ordered a second set within a week.", "name": "Ananya R.", "role": "Customer, Pune", "sample": True},
            {"quote": "Thoughtful from the first message to the delivery. It felt personal.", "name": "Karthik & Meera", "role": "Customers, Chennai", "sample": True},
            {"quote": "Quality you can feel, and they reply on WhatsApp in minutes.", "name": "Riya S.", "role": "Customer, Delhi", "sample": True}]},
        "faq": {"eyebrow": "FAQ", "headline": "Good *questions*.", "lead": "Still unsure? Message us — a human replies.", "cta": cta("Ask us", "#contact"), "items": [
            {"q": "How long does delivery take?", "a": "3–5 working days across India. Metro cities usually in 2."},
            {"q": "Can I return or exchange?", "a": "Yes — 30 days, no questions, free pickup from your door."},
            {"q": "Do you ship abroad?", "a": "We ship to the UAE, UK and US. Duties are calculated at checkout."},
            {"q": "How should I care for it?", "a": "Cold wash, gentle cycle, line dry in shade. It softens with every wash."},
            {"q": "Do you take custom orders?", "a": "For bulk and gifting, yes. Write to us with dates and quantities."}]},
        "cta": {"headline": f"Come see *{d['brand']}*.", "text": "New pieces land every week. Be first in line.", "cta": cta(d["hero_cta"]), "secondary": cta("WhatsApp us", "#")},
        "footer": {"brand": d["brand"], "tagline": d["lead"].split(".")[0] + ".", "cta": cta(d["hero_cta"]), "email": "hello@example.com", "phone": "+91 98765 43210",
                   "address": "12 Example Street, India", "columns": [{"title": "Shop", "links": [{"label": l, "href": "#"} for l in d["links"]]},
                   {"title": "Help", "links": [{"label": x, "href": "#"} for x in ("Shipping", "Returns", "Care guide", "Contact")]},
                   {"title": "Company", "links": [{"label": x, "href": "#"} for x in ("About", "Journal", "Careers")]}],
                   "socials": [{"label": "Instagram", "href": "#"}, {"label": "WhatsApp", "href": "#"}, {"label": "Pinterest", "href": "#"}],
                   "legal": f"© 2026 {d['brand']}. All rights reserved.", "legal_links": [{"label": "Privacy", "href": "#"}, {"label": "Terms", "href": "#"}]},
    }


ENTRY = """{fonts}
import "../../src/styles/globals.css";
import "./fonts.css";
import "./tokens.css";
import {{ createRoot }} from "react-dom/client";
import {{ MotionConfig }} from "framer-motion";
import {{ registry as v1 }} from "@/components/sections/registry";
import {{ registryV2 }} from "@/components/sections/v2/registry-v2";
import content from "./content.json";

const registry = {{ ...v1, ...registryV2 }} as Record<string, (p: {{ content: any; surface?: any }}) => any>;
const sections = {sections};
const block = (s: {{ key: string; id: string; surface: string }}) => {{ const C = registry[s.id]; return <C key={{s.key}} content={{(content as any)[s.key]}} surface={{s.surface}} />; }};
createRoot(document.getElementById("root")!).render(
  <MotionConfig reducedMotion="user">
    {{[sections[0]].map(block)}}
    <main className={{sections[sections.length - 1].id === "FOOTER-03" ? "relative z-10 bg-bg" : undefined}}>{{sections.slice(1, -1).map(block)}}</main>
    {{[sections[sections.length - 1]].map(block)}}
  </MotionConfig>,
);
"""

for name, d in SITES.items():
    rec = dna[name]
    lay = rec["dna"]["layouts"]
    hero = rec["dna"]["hero"]
    catalog = {**json.loads((V2.parent / "api/app/library/catalog.json").read_text(encoding="utf-8")), **json.loads((V2 / "library/catalog-v2.json").read_text(encoding="utf-8"))}
    hero_schema = catalog[hero].get("schema") or hero
    surfaces = {"stats": "elevated", "cta": "accent"}
    secs = [{"key": "nav", "id": rec["dna"]["nav"], "surface": "base"}, {"key": "hero", "id": hero, "surface": "base"}]
    secs += [{"key": k, "id": v, "surface": surfaces.get(k, "base")} for k, v in lay.items()]
    secs.append({"key": "footer", "id": rec["dna"]["footer"], "surface": "base"})
    out = R / "demo" / d["slug"]
    out.mkdir(parents=True, exist_ok=True)
    imports, fcss = fonts_for(rec["dna"]["type"])
    (out / "fonts.css").write_text(fcss, encoding="utf-8")
    (out / "tokens.css").write_text(":root {\n" + "\n".join(f"  --{k}: {v};" for k, v in rec["tokens"].items()) + "\n}\n", encoding="utf-8")
    (out / "content.json").write_text(json.dumps(content_for(name, d, {"hero_schema": hero_schema}), ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "entry.tsx").write_text(ENTRY.format(fonts=imports, sections=json.dumps(secs)), encoding="utf-8")
    (out / "index.html").write_text(f'<!doctype html><html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=device-width, initial-scale=1"/><title>{d["brand"]} · v2</title></head><body><div id="root"></div><script type="module" src="./entry.tsx"></script></body></html>\n', encoding="utf-8")
    print(d["slug"], rec["dna"]["style"], hero, "schema", hero_schema)
