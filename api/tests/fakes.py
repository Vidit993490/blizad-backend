"""Test doubles: a scripted LLM, a recipe-driven fake director, and schema-driven fake copy."""
from __future__ import annotations

import json
from collections.abc import Callable
from typing import Any

from app.pipeline.library import Library
from app.pipeline.props import Node
from app.pipeline.schemas import Brief


def value_for(node: Node, name: str = "x") -> Any:
    """Smallest valid value for a props node (respects array bounds and exact lengths)."""
    if node.array:
        a = node.array
        n = min(a.allowed_lengths) if a.allowed_lengths else max(a.min_len, 1 if a.max_len is None else a.min_len)
        return [_one(node, f"{name}{i}") for i in range(n)]
    return _one(node, name)


def _one(node: Node, name: str) -> Any:
    if node.kind == "string":
        return "#contact" if name == "href" else f"Sample {name}"
    if node.kind == "number":
        return 3
    if node.kind == "boolean":
        return False
    if node.kind == "cta":
        return {"label": "Book a call", "href": "#contact"}
    if node.kind == "image":
        return {"alt": f"Photo {name}", "image_prompt": "studio photograph, soft light, 35mm, muted grade"}
    return {f.name: value_for(f.node, f.name) for f in node.fields if not f.optional}


def fake_content(plan: Any, lib: Library) -> dict[str, Any]:
    return {key: value_for(lib.schema(eid).tree) for key, eid in plan.section_ids().items()}


def flag_samples(content: dict[str, Any], plan: Any) -> dict[str, Any]:
    """Mark invented stats, testimonials and prices as sample, so the fixture passes the honesty checks."""
    for key, entry_id in plan.section_ids().items():
        if entry_id.startswith(("STATS", "TESTI")):
            for item in content[key]["items"]:
                item["sample"] = True
        if entry_id.startswith("PRICING"):
            for item in content[key]["plans"]:
                item["sample"] = True
    return content


def fake_plan(brief: Brief, lib: Library, archetype: str) -> dict[str, Any]:
    """Home page from the industry's first recipe, honouring archetype allow-lists and rhythm rules."""
    arch, catalog = lib.archetypes[archetype], lib.catalog
    recipe = lib.recipes["recipes"][lib.recipes["industry_to_recipe"][brief.industry][0]]
    chosen: dict[str, str] = {}
    sections: list[dict[str, str]] = []
    previous_family, inverse_used, accent_used = None, False, False
    for slot in recipe["slots"]:
        allowed = arch["allowed"].get(slot["slot"]) if slot["slot"] in ("nav", "hero", "footer") else None
        options = [o for o in slot["options"] if (o in allowed if allowed else archetype in catalog[o]["archetypes"])]
        options = options or (allowed or [])
        if slot["slot"] in ("nav", "footer"):
            chosen[slot["slot"]] = options[0]
            continue
        if not options:
            continue
        pick = next((o for o in options if catalog[o]["family"] != previous_family), None)
        if pick is None:
            continue
        surface = slot["surface"] or "base"
        if surface == "inverse" and inverse_used or surface == "accent" and accent_used:
            surface = "base"
        inverse_used |= surface == "inverse"
        accent_used |= surface == "accent"
        sections.append({"key": slot["slot"].replace("-", "_"), "id": pick, "surface": surface, "intent": slot["slot"]})
        previous_family = catalog[pick]["family"]
    return {
        "reasoning": "fixture",
        "archetype": archetype,
        "theme": {"accent": arch["accentOptions"][0], "accent_2": None, "font_pair": 0, "motion_level": 3, "mode": arch["mode"]},
        "nav": {"id": chosen["nav"], "cta_label": brief.primary_cta},
        "footer": {"id": chosen["footer"]},
        "pages": [{"slug": "/", "title": "Home", "sections": sections}],
    }


def fake_brief(**overrides: Any) -> dict[str, Any]:
    base = {
        "business_name": "Northline Studio", "one_liner": "Brand and web studio for D2C founders",
        "industry": "agency_branding", "sub_industry": "branding", "audience": "D2C founders", "primary_goal": "leads",
        "primary_cta": "Book a call", "personality": {"energy": 3, "luxury": 4, "playfulness": 3, "tech": 2, "trust": 3},
        "tone_words": ["calm", "sharp", "warm"], "mode_preference": "any", "brand_colors": [], "pages": ["home"],
        "provided_content": {}, "assets": {}, "style_hints": [], "assumptions": [],
    }
    return {**base, **overrides}


class ScriptedLLM:
    """Replies come from per-stage handlers; every call is recorded for assertions."""

    def __init__(self, **handlers: Callable[[str, str], Any]):
        self.handlers, self.calls = handlers, []

    def complete_json(self, *, stage: str, system: str, user: str, temperature: float) -> str:
        self.calls.append({"stage": stage, "system": system, "user": user, "temperature": temperature})
        attempt = sum(c["stage"] == stage for c in self.calls)
        reply: Any | None = self.handlers[stage](user, system) if not isinstance(self.handlers[stage], list) else self.handlers[stage][min(attempt, len(self.handlers[stage])) - 1]
        return reply if isinstance(reply, str) else json.dumps(reply)
