"""Generate one schema-valid content fixture per catalog entry for the renderer smoke page.

Fixtures come from the same parser the pipeline validates LLM output with (app/pipeline/props.py),
so the smoke page exercises the real content contract, not hand-written guesses. Optional fields are
included so every code path in a component renders. Image slots have no `src` (the generator never
invents URLs), which also proves components cope with the placeholder state.

Usage: PYTHONPATH=. python tools/gen_smoke_fixtures.py   -> ../renderer/src/smoke/fixtures.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from app.pipeline.props import ArraySpec, Field_, Node, SectionSchema

LIB = Path(__file__).resolve().parents[1] / "app" / "library"
OUT = Path(__file__).resolve().parents[2] / "renderer" / "src" / "smoke" / "fixtures.json"

# Fields whose string value must be a specific shape rather than generic text.
ICONS = ["zap", "shield", "chart", "layers", "users", "globe", "sparkles", "clock"]


_href_counter = 0


def string_for(name: str, i: int) -> str:
    global _href_counter
    n = name.lower()
    if n in {"href", "url", "link"} or n.endswith("href"):
        _href_counter += 1  # globally unique: several components key lists by href
        return f"#section-{_href_counter}"
    if n == "icon":
        return ICONS[i % len(ICONS)]
    if n in {"email"}:
        return "hello@northwind.example"
    if n in {"phone"}:
        return "+1 555 0100"
    if n in {"headline", "title"} and n == "headline":
        return f"Growth built for *real* teams {i + 1}"
    if n in {"price", "amount"}:
        return f"{(i + 1) * 49}"
    if n in {"rating"}:
        return "4.9"
    return f"{name.replace('_', ' ').capitalize()} sample {i + 1}"


def length_for(spec: ArraySpec) -> int:
    n = spec.allowed_lengths[0] if spec.allowed_lengths else max(spec.min_len, 3)
    return min(n, spec.max_len) if spec.max_len is not None else n


def build(node: Node, name: str, i: int = 0):
    """Value for `node` (without its array wrapper)."""
    if node.kind == "string":
        return string_for(name, i)
    if node.kind == "number":
        return float(10 * (i + 1)) if name != "decimals" else 0.0
    if node.kind == "boolean":
        return False
    if node.kind == "cta":
        global _href_counter
        _href_counter += 1
        return {"label": f"{name.capitalize()} action", "href": f"#{name}-{_href_counter}"}
    if node.kind == "image":
        return {"alt": f"{name} image {i + 1}", "image_prompt": f"abstract {name} visual", "sample": True}
    return {f.name: field_value(f, i) for f in node.fields}


def field_value(f: Field_, i: int):
    if f.node.array:
        return [build(f.node, f.name, k) for k in range(length_for(f.node.array))]
    return build(f.node, f.name, i)


def main() -> int:
    catalog = json.loads((LIB / "catalog.json").read_text(encoding="utf8"))
    out: dict[str, dict] = {}
    bad = 0
    for entry_id in catalog:
        schema = SectionSchema(entry_id, catalog)
        data = {f.name: field_value(f, 0) for f in schema.tree.fields}
        _, problems = schema.validate(data)
        if problems:
            bad += 1
            print(f"{entry_id}: {problems}", file=sys.stderr)
        out[entry_id] = data
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf8")
    print(f"wrote {len(out)} fixtures to {OUT} ({bad} invalid)")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
