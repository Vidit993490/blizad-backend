"""One-off converter: design-skill-pack markdown -> JSON data files in app/library.

Run:  python -I tools/build_library.py
Output is hand-reviewed once (plan Phase 1 exit gate) and then treated as source of truth;
this script exists so the conversion is reproducible, not so it runs at deploy time.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
PACK = HERE / "pack_source"
OUT = HERE.parent / "app" / "library"


def ts_object_to_json(body: str) -> dict:
    text = "{\n" + body + "\n}"
    text = re.sub(r"(?m)^(\s*)(\w+):", r'\1"\2":', text)  # quote bare keys at line start
    text = re.sub(r"([{,]\s*)(\w+):", r'\1"\2":', text)  # quote bare keys inline
    text = re.sub(r",(\s*[}\]])", r"\1", text)  # trailing commas
    return json.loads(text)


def parse_archetypes() -> dict:
    md = (PACK / "03-archetypes.md").read_text(encoding="utf-8")
    archetypes = {}
    for name, body in re.findall(r"```ts\n(\w+): \{\n(.*?)\n\}\n```", md, re.S):
        archetypes[name] = ts_object_to_json(body)

    # Summary table: allowed navs / heroes / footers + motion default.
    table = md.split("## 0. Summary table")[1].split("\n---\n")[0]
    for line in table.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 6 and cells[0] in archetypes:
            name, _mode, motion, navs, heroes, footers = cells
            archetypes[name]["motionDefault"] = int(motion)
            archetypes[name]["allowed"] = {
                "nav": [x.strip() for x in navs.split(",")],
                "hero": [x.strip() for x in heroes.split(",")],
                "footer": [x.strip() for x in footers.split(",")],
            }
    return archetypes


def parse_matrix() -> dict:
    md = (PACK / "02-intake-classifier.md").read_text(encoding="utf-8")
    section = md.split("## 4. Archetype selection matrix")[1].split("### Archetype personality profiles")[0]
    matrix = {}
    for line in section.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 4 and re.fullmatch(r"[a-z0-9_]+", cells[0]):
            matrix[cells[0]] = cells[1:]
    profile_section = md.split("### Archetype personality profiles")[1].split("### Hard overrides")[0]
    profiles = {}
    for line in profile_section.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 6 and re.fullmatch(r"[A-H]_[A-Z_]+", cells[0]):
            profiles[cells[0]] = dict(zip(["energy", "luxury", "playfulness", "tech", "trust"], map(int, cells[1:])))
    looks = {}
    looks_section = md.split("## 3. The 8 archetypes")[1].split("\n---\n")[0]
    for line in looks_section.splitlines():
        cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
        if len(cells) == 4 and re.fullmatch(r"[A-H]_[A-Z_]+", cells[0]):
            looks[cells[0]] = {"name": cells[1], "look": cells[2]}
    return {"top3_by_industry": matrix, "personality_profiles": profiles, "looks": looks}


def parse_recipes() -> dict:
    md = (PACK / "11-page-recipes.md").read_text(encoding="utf-8")
    recipes = {}
    for rid, title, body in re.findall(r"## (R\d+) · ([^\n]+)\n```\n(.*?)\n```", md, re.S):
        slots = []
        for line in body.splitlines():
            m = re.match(r"(\w[\w-]*):\s+(.*)", line)
            if not m:
                continue
            slot, rest = m.groups()
            optional = "(opt" in rest or "(only if" in rest or "(if " in rest
            surface = "inverse" if "[inverse]" in rest else "accent" if "[accent]" in rest else None
            ids = re.findall(r"[A-Z]+-\d{2}", rest)
            slots.append({"slot": slot, "options": ids, "optional": optional, "surface": surface})
        recipes[rid] = {"title": title, "slots": slots}
    industry_map = {}
    mapping = md.split("## Industry → recipe map")[1].split("\n---\n")[0]
    for line in mapping.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 2 and re.fullmatch(r"R\d+.*", cells[1]):
            for industry in re.findall(r"[a-z0-9_]+", re.sub(r"\([^)]*\)", "", cells[0])):
                # An industry can list several recipes (fintech: product vs advisory); keep all, in order.
                industry_map.setdefault(industry, []).append(re.match(r"R\d+", cells[1]).group(0))
    return {"recipes": recipes, "industry_to_recipe": industry_map}


def parse_qa_checklist() -> str:
    """Sections 1-4 of 12-qa-antislop.md (slop list, premium signals, a11y, rubric), verbatim, for P5."""
    md = (PACK / "12-qa-antislop.md").read_text(encoding="utf-8")
    body = md.split("## 1. ")[1].split("## 5. Automated checks")[0]
    return "## 1. " + body.strip() + "\n"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "qa_checklist.md").write_text(parse_qa_checklist(), encoding="utf-8")
    print("wrote qa_checklist.md")
    for filename, data in [
        ("archetypes.json", parse_archetypes()),
        ("matrix.json", parse_matrix()),
        ("recipes.json", parse_recipes()),
    ]:
        (OUT / filename).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print("wrote", filename)


if __name__ == "__main__":
    main()
