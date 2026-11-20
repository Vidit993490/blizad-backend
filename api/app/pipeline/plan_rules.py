"""validate_plan: deterministic rhythm and ID checks run after P2 (01-orchestrator section 4, 11-page-recipes).

Returns human-readable violations. An empty list means the plan may proceed; otherwise the
orchestrator retries P2 once with the list appended.
"""
from __future__ import annotations

from app.pipeline.library import Library
from app.pipeline.schemas import Plan, PlanPage

MAX_INVERSE_PER_PAGE = 1
MAX_ACCENT_PER_PAGE = 1
HOME_BODY_SECTIONS = (5, 10)  # body = all but the hero. Pack text says 6-10, but its own R10 recipe has 5
# The pack's own inner-page recipes (11-page-recipes) have no hero on Work/About and a single
# CONTACT-01 section, so inner pages need only 1 section; a hero is required on the home page only.
INNER_BODY_SECTIONS = (1, 6)
CHROME_FAMILIES = frozenset({"nav", "footer"})


def _check_chrome(plan: Plan, lib: Library) -> list[str]:
    arch = lib.archetypes[plan.archetype]
    out = []
    for slot, chosen in (("nav", plan.nav.id), ("footer", plan.footer.id)):
        if chosen not in lib.catalog:
            out.append(f"{slot}: unknown id {chosen}")
        elif lib.catalog[chosen]["family"] != slot:
            out.append(f"{slot}: {chosen} is a {lib.catalog[chosen]['family']}, not a {slot}")
        elif chosen not in arch["allowed"][slot]:
            out.append(f"{slot}: {chosen} not allowed for {plan.archetype} (allowed: {', '.join(arch['allowed'][slot])})")
    return out


def _check_page(page: PlanPage, plan: Plan, lib: Library) -> list[str]:
    out: list[str] = []
    where = f"page {page.slug}"
    keys = [s.key for s in page.sections]
    out += [f"{where}: duplicate section key {k}" for k in sorted({k for k in keys if keys.count(k) > 1})]
    allowed_heroes = lib.archetypes[plan.archetype]["allowed"]["hero"]
    previous_family = None
    for index, s in enumerate(page.sections):
        entry = lib.catalog.get(s.id)
        if entry is None:
            out.append(f"{where}: {s.key} uses unknown id {s.id}")
            previous_family = None
            continue
        if entry["family"] in CHROME_FAMILIES:
            out.append(f"{where}: {s.key} is {s.id}; nav and footer belong in the top-level fields")
        if plan.archetype not in entry["archetypes"]:
            out.append(f"{where}: {s.key} {s.id} not allowed for {plan.archetype}")
        if s.id.startswith("HERO") and s.id not in allowed_heroes:
            out.append(f"{where}: {s.key} {s.id} not in the archetype's hero list ({', '.join(allowed_heroes)})")
        if previous_family == entry["family"]:
            out.append(f"{where}: {s.key} {s.id} repeats family '{entry['family']}' of the previous section")
        previous_family = entry["family"]
        if index == 0 and page.slug == "/" and not s.id.startswith("HERO"):
            out.append(f"{where}: first section must be a hero, got {s.id}")
    inverse = sum(s.surface == "inverse" for s in page.sections)
    accent = sum(s.surface == "accent" for s in page.sections)
    if inverse > MAX_INVERSE_PER_PAGE:
        out.append(f"{where}: {inverse} inverse sections, max {MAX_INVERSE_PER_PAGE}")
    if accent > MAX_ACCENT_PER_PAGE:
        out.append(f"{where}: {accent} accent sections, max {MAX_ACCENT_PER_PAGE}")
    body = sum(not s.id.startswith("HERO") for s in page.sections)
    low, high = HOME_BODY_SECTIONS if page.slug == "/" else INNER_BODY_SECTIONS
    if not low <= body <= high:
        out.append(f"{where}: {body} body sections besides the hero, expected {low}-{high}")
    return out


def validate_plan(plan: Plan, lib: Library, *, single_page: bool = False) -> list[str]:
    """`single_page`: the brief asked for one page, so the plan must be exactly one page (the renderer is single-page)."""
    violations = _check_chrome(plan, lib)
    if single_page and len(plan.pages) != 1:
        violations.append(f"the brief is a one-page site, but the plan has {len(plan.pages)} pages; use exactly one page with slug '/'")
    slugs = [p.slug for p in plan.pages]
    violations += [f"duplicate page slug {s}" for s in sorted({s for s in slugs if slugs.count(s) > 1})]
    if "/" not in slugs:
        violations.append("a home page with slug '/' is required")
    all_keys = [s.key for p in plan.pages for s in p.sections]
    violations += [f"section key {k} is used on more than one page" for k in sorted({k for k in all_keys if all_keys.count(k) > 1})]
    if "nav" in all_keys or "footer" in all_keys:
        violations.append("section keys 'nav' and 'footer' are reserved")
    for page in plan.pages:
        violations += _check_page(page, plan, lib)
    return violations
