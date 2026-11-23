"""Manual live run: python tools/run_live.py [brief_index] [tag]. Spends real tokens; prints a report, never the key."""
from __future__ import annotations

import json
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.config import get_settings  # noqa: E402
from app.core.llm import from_env  # noqa: E402
from app.jobs.runner import version_payload  # noqa: E402
from app.pipeline.library import load_v2  # noqa: E402
from app.pipeline.llm import LLMUnavailable, StageError  # noqa: E402
from app.pipeline.orchestrator import generate_site  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / ".live_out"

BRIEFS = [
    "A boutique brand and web studio in Pune for D2C founders. Calm, sharp, premium. Goal: book discovery calls.",
    "Smile Dental Clinic in Mumbai: family dentistry, implants, aligners. Warm, trustworthy. Goal: online appointments.",
    "A B2B SaaS that automates GST invoice reconciliation for CFOs at mid-size companies. Goal: demo requests.",
    "Ember & Oak, a cosy neighbourhood cafe and bakery in Bengaluru. Playful, warm. Goal: footfall and catering orders.",
    "A fintech app for freelancers to track taxes and get instant advance payouts. Goal: app signups.",
    # Edge cases: one-page, light mode, older-audience clinic, very dark brand colour, no facts.
    "A one-page site for Kaveri Photography, a wedding photographer in Chennai. Just a single page. Goal: bookings.",
    "A clean, white, airy site for Linen & Co, a home textile brand selling bedsheets online. Light mode please. Goal: sales.",
    "Sharma Eye Care, a clinic in Jaipur whose patients are mostly over 60. Large readable text, calm and trustworthy. Goal: appointments.",
    "Nightshade Records, an indie music label. Our brand colour is #0B0B12. Goal: awareness and demo submissions.",
    "I want a website for my business.",
    "Aesthetica Shop, an online fashion store for on-trend women's clothing and accessories. Stylish, confident. Goal: sales.",
]


def recent_from_disk() -> list[dict]:
    """Stand-in for JobStore.recent_styles: the DNAs of earlier live runs, newest first."""
    files = sorted(OUT.glob("brief*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    styles = []
    for f in files:
        if f.stem.endswith("_failed"):
            continue
        style = (json.loads(f.read_text()).get("plan") or {}).get("style")
        if style:
            styles.append(style)
    return styles[:40]


def main() -> int:
    idx = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    tag = sys.argv[2] if len(sys.argv) > 2 else ""  # output file suffix, so an A/B run keeps the earlier outputs
    llm = from_env()
    log: list[dict] = []
    inner = llm.complete_json

    def recording(**kw):  # keep every prompt/reply for debugging; .live_out is gitignored
        reply = inner(**kw)
        log.append({"stage": kw["stage"], "user": kw["user"][-1500:], "reply": reply})
        return reply

    llm.complete_json = recording  # type: ignore[method-assign]
    stages: list[str] = []
    OUT.mkdir(exist_ok=True)
    # Same path as the worker: settings.style_engine, one page, a fresh salt, and memory of earlier looks.
    v2 = load_v2() if get_settings().style_engine == "v2" else None
    try:
        site = generate_site(llm, BRIEFS[idx], on_stage=stages.append, single_page=True,
                             v2=v2, salt=str(uuid.uuid4()), recent=recent_from_disk())
    except (StageError, LLMUnavailable) as e:
        (OUT / f"brief{idx}{tag}_failed.json").write_text(json.dumps(log, indent=2))
        print("FAILED:", type(e).__name__, getattr(e, "code", ""), getattr(e, "stage", ""))
        for p in getattr(e, "problems", [str(e)])[:15]:
            print("  -", p)
        print("stages:", stages, "| tokens:", llm.total_tokens)
        return 1
    print("stages:", stages)
    print("industry:", site.brief.industry, "| archetype:", site.plan.archetype, "| engine:", "v2" if v2 else "v1")
    if site.plan.style:
        s = site.plan.style
        print("style:", s["style"], s["mode"], s["palette"], s["type"], s["nav"], s["hero"], s["footer"], f"shape={s['shape']}")
    print("score:", site.score, "| status:", site.review_status, "| regenerations:", site.regenerations)
    for page in site.plan.pages:
        print(" page", page.slug, [s.id for s in page.sections])
    print("remaining issues:", [(i.severity, i.path, i.problem) for i in site.remaining_issues])
    print("dropped patches:", list(site.dropped_patches))
    print("tokens used:", llm.total_tokens, "|", [(u.stage, round(u.seconds, 1)) for u in llm.usage])
    print("usage:", json.dumps([[u.stage, u.model, u.prompt_tokens, u.completion_tokens] for u in llm.usage]))
    # The exact wb_versions payload, so renderer/tools/serve_demo.mjs can render it through the production build path.
    (OUT / f"brief{idx}{tag}.json").write_text(json.dumps(version_payload(site), indent=2))
    print(f"saved .live_out/brief{idx}{tag}.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
