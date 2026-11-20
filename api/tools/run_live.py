"""Manual live run: python tools/run_live.py [brief_index]. Spends real tokens; prints a report, never the key."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.llm import from_env  # noqa: E402
from app.pipeline.llm import LLMUnavailable, StageError  # noqa: E402
from app.pipeline.orchestrator import generate_site  # noqa: E402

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
]


def main() -> int:
    idx = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    llm = from_env()
    log: list[dict] = []
    inner = llm.complete_json

    def recording(**kw):  # keep every prompt/reply for debugging; .live_out is gitignored
        reply = inner(**kw)
        log.append({"stage": kw["stage"], "user": kw["user"][-1500:], "reply": reply})
        return reply

    llm.complete_json = recording  # type: ignore[method-assign]
    stages: list[str] = []
    try:
        site = generate_site(llm, BRIEFS[idx], on_stage=stages.append)
    except (StageError, LLMUnavailable) as e:
        out = Path(__file__).resolve().parents[1] / ".live_out"
        out.mkdir(exist_ok=True)
        (out / f"brief{idx}_failed.json").write_text(json.dumps(log, indent=2))
        print("FAILED:", type(e).__name__, getattr(e, "code", ""), getattr(e, "stage", ""))
        for p in getattr(e, "problems", [str(e)])[:15]:
            print("  -", p)
        print("stages:", stages, "| tokens:", llm.total_tokens)
        return 1
    print("stages:", stages)
    print("industry:", site.brief.industry, "| archetype:", site.plan.archetype)
    print("score:", site.score, "| status:", site.review_status, "| regenerations:", site.regenerations)
    for page in site.plan.pages:
        print(" page", page.slug, [s.id for s in page.sections])
    print("remaining issues:", [(i.severity, i.path, i.problem) for i in site.remaining_issues])
    print("dropped patches:", list(site.dropped_patches))
    print("tokens used:", llm.total_tokens, "|", [(u.stage, round(u.seconds, 1)) for u in llm.usage])
    out = Path(__file__).resolve().parents[1] / ".live_out"
    out.mkdir(exist_ok=True)
    (out / f"brief{idx}.json").write_text(json.dumps({"plan": site.plan.model_dump(mode="json"), "content": site.content}, indent=2))
    print("saved .live_out/brief%d.json" % idx)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
