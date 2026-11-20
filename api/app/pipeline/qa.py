"""Automated QA: deterministic checks run before the P5 reviewer (port of 12-qa-antislop section 5).

Every issue carries a JSON pointer `path` into the document {plan, content, tokens}, so lint
results and reviewer patches share one addressing scheme and patching.apply_patch takes them as is:
"/content/hero/headline", "/plan/pages/0/sections/2/surface", "/tokens/accent".
"""
from __future__ import annotations

import re
from collections.abc import Callable, Iterator
from typing import Any, Literal

from pydantic import BaseModel

from app.pipeline.color import contrast
from app.pipeline.director_v2 import validate_plan_v2
from app.pipeline.library import Library, load_v2
from app.pipeline.plan_rules import validate_plan
from app.pipeline.schemas import Brief, Plan

Severity = Literal["high", "medium", "low"]
CONTRAST_FLOORS = (
    ("fg", "bg", 7.0, "body text"),
    ("fg-muted", "bg", 4.5, "muted text"),
    ("accent-fg", "accent", 4.5, "button text"),
    ("accent", "bg", 3.0, "accent on background"),
    ("inv-fg", "inv-bg", 7.0, "inverse text"),
)
HERO_HEADLINE_WORDS, SECTION_HEADLINE_WORDS = 9, 10
MAX_DISTINCT_CTA_LABELS = 3
SAFE_URL = re.compile(r"^(https://|mailto:|tel:|#|/(?!/))", re.IGNORECASE)
URL_FIELDS = {"href", "src", "video_src", "logoSrc"}
# Sections whose whole purpose is naming real clients or awards; without brief data they are dishonest.
CLIENT_FAMILY_IDS = ("LOGOS-01", "LOGOS-02")
MEDIA_EXT = re.compile(r"\.(jpg|jpeg|png|webp|gif|mp4|webm|svg)(\?|$)", re.IGNORECASE)


class Issue(BaseModel):
    severity: Severity
    path: str
    problem: str
    fix: Any = None


def pointer(*parts: Any) -> str:
    return "/" + "/".join(str(p).replace("~", "~0").replace("/", "~1") for p in parts)


def _banned_pattern(words: list[str]) -> re.Pattern[str]:
    ordered = sorted(words, key=len, reverse=True)
    return re.compile(r"(?<![\w-])(" + "|".join(re.escape(w) for w in ordered) + r")(?![\w-])", re.IGNORECASE)


def walk(node: Any, path: tuple[Any, ...] = ()) -> Iterator[tuple[tuple[Any, ...], Any]]:
    if isinstance(node, dict):
        for k, v in node.items():
            yield from walk(v, (*path, k))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from walk(v, (*path, i))
    else:
        yield path, node


def _word_count(text: str) -> int:
    return len(text.replace("*", "").split())


def check_tokens(tokens: dict[str, str]) -> list[Issue]:
    out = []
    for fg, bg, minimum, label in CONTRAST_FLOORS:
        ratio = contrast(tokens[fg], tokens[bg])
        if ratio < minimum:
            out.append(Issue(severity="high", path=pointer("tokens", fg), problem=f"{label} contrast {ratio:.2f} < {minimum}"))
    return out


def check_plan(plan: Plan, lib: Library, brief: Brief) -> list[Issue]:
    schema_of: Callable[[str], str]
    if plan.style:  # v2: archetype allow-lists do not apply; v2 layouts are checked by their shared content schema
        v2 = load_v2()
        violations = validate_plan_v2(plan, v2)
        schema_of = v2.schema_of
    else:
        violations = validate_plan(plan, lib, single_page=len(brief.pages) == 1)
        schema_of = lambda entry_id: entry_id
    out = [Issue(severity="high", path="/plan", problem=v) for v in violations]
    clients = brief.provided_content.clients
    for pi, page in enumerate(plan.pages):
        for si, s in enumerate(page.sections):
            if s.id in lib.catalog and schema_of(s.id) in CLIENT_FAMILY_IDS and not clients:
                out.append(Issue(severity="high", path=pointer("plan", "pages", pi, "sections", si, "id"),
                                 problem=f"{s.id} names client logos but the brief gave no real clients (invented logos)"))
    return out


def check_content(content: dict[str, Any], plan: Plan, lib: Library, brief: Brief) -> list[Issue]:
    banned = _banned_pattern(lib.copy_rules["banned"])
    out: list[Issue] = []
    labels: set[str] = set()
    for path, value in walk(content):
        if not isinstance(value, str):
            continue
        ptr, leaf = pointer("content", *path), str(path[-1])
        for m in banned.finditer(value):
            out.append(Issue(severity="medium", path=ptr, problem=f'banned phrase "{m.group(1).lower()}"'))
        if leaf == "headline":
            limit = HERO_HEADLINE_WORDS if str(path[0]) in _hero_keys(plan) else SECTION_HEADLINE_WORDS
            if _word_count(value) > limit:
                out.append(Issue(severity="medium", path=ptr, problem=f"headline has {_word_count(value)} words, max {limit}"))
        if value.count("*") > 4:
            out.append(Issue(severity="low", path=ptr, problem="more than 2 emphasis words"))
        if leaf in URL_FIELDS and value and not SAFE_URL.match(value.strip()):
            out.append(Issue(severity="high", path=ptr, problem=f"unsafe or unsupported url scheme: {value[:40]!r}"))
        if leaf in {"src", "video_src", "logoSrc"} and MEDIA_EXT.search(value) and not brief.assets.images and not brief.assets.logo and not brief.assets.video:
            out.append(Issue(severity="high", path=ptr, problem="media url given but the user supplied no assets (invented media)"))
        if leaf == "label" and path[-2:-1] and str(path[-2]) in {"cta", "primary"}:
            labels.add(value.strip().lower())
    if len(labels) > MAX_DISTINCT_CTA_LABELS:
        out.append(Issue(severity="low", path="/", problem=f"too many different CTA labels: {', '.join(sorted(labels))}"))
    out += _check_honesty(content, plan, brief)
    return out


def _hero_keys(plan: Plan) -> set[str]:
    return {s.key for p in plan.pages for s in p.sections if s.id.startswith("HERO")}


def _check_honesty(content: dict[str, Any], plan: Plan, brief: Brief) -> list[Issue]:
    """Invented proof must be flagged sample:true so the editor can highlight it (copy rule 10)."""
    out = []
    given = brief.provided_content
    for key, entry_id in plan.section_ids().items():
        data = content.get(key)
        if not isinstance(data, dict):
            continue
        if entry_id.startswith("STATS") and not given.stats:
            for i, item in enumerate(data.get("items", [])):
                if not item.get("sample"):
                    out.append(Issue(severity="high", path=pointer("content", key, "items", i), problem="stat not given in the brief but not flagged sample", fix={"sample": True}))
        if entry_id.startswith("TESTI") and not given.testimonials:
            for i, item in enumerate(data.get("items", [])):
                if not item.get("sample"):
                    out.append(Issue(severity="high", path=pointer("content", key, "items", i), problem="testimonial not given in the brief but not flagged sample", fix={"sample": True}))
        if entry_id.startswith("PRICING"):  # the brief has no price field, so every price is invented
            for i, item in enumerate(data.get("plans", [])):
                if not item.get("sample"):
                    out.append(Issue(severity="high", path=pointer("content", key, "plans", i), problem="price not given by the user but not flagged sample", fix={"sample": True}))
    return out


def run_automated_checks(brief: Brief, plan: Plan, content: dict[str, Any], tokens: dict[str, str], lib: Library) -> list[Issue]:
    return check_tokens(tokens) + check_plan(plan, lib, brief) + check_content(content, plan, lib, brief)
