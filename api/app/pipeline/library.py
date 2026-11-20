"""Loads the static library (JSON data and prompt templates) once per process.

Everything the pipeline "knows" about design lives in app/library as data. This module is
the only reader, so the rest of the pipeline never touches the filesystem.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field, replace
from functools import lru_cache
from pathlib import Path
from typing import Any

from app.pipeline import style_dna
from app.pipeline.props import SectionSchema
from app.pipeline.style_dna import V2Library

LIBRARY_DIR = Path(__file__).resolve().parent.parent / "library"
_PLACEHOLDER = re.compile(r"\{\{(\w+)\}\}")


@dataclass(frozen=True)
class Prompt:
    name: str
    version: str
    template: str

    @property
    def placeholders(self) -> frozenset[str]:
        return frozenset(_PLACEHOLDER.findall(self.template))

    def render(self, **values: str) -> str:
        """Fill every {{placeholder}} in one pass, so injected text is never re-expanded."""
        if set(values) != self.placeholders:
            raise ValueError(
                f"prompt {self.name}: expected {sorted(self.placeholders)}, got {sorted(values)}"
            )
        return _PLACEHOLDER.sub(lambda m: values[m.group(1)], self.template)


def _read_json(name: str) -> dict[str, Any]:
    data: dict[str, Any] = json.loads((LIBRARY_DIR / name).read_text(encoding="utf-8"))
    return data


def _read_prompt(name: str) -> Prompt:
    first, _, body = (LIBRARY_DIR / "prompts" / f"{name}.txt").read_text(encoding="utf-8").partition("\n")
    if not first.startswith("#version:"):
        raise ValueError(f"prompt {name}: first line must be '#version: <id>'")
    return Prompt(name, first.removeprefix("#version:").strip(), body.strip())


@dataclass
class Library:
    catalog: dict[str, dict[str, Any]]
    archetypes: dict[str, dict[str, Any]]
    matrix: dict[str, Any]
    recipes: dict[str, Any]
    copy_rules: dict[str, Any]
    qa_checklist: str
    prompts: dict[str, Prompt]
    _schemas: dict[str, SectionSchema] = field(default_factory=dict, repr=False)

    def schema(self, entry_id: str) -> SectionSchema:
        if entry_id not in self._schemas:
            self._schemas[entry_id] = SectionSchema(entry_id, self.catalog)
        return self._schemas[entry_id]

    @property
    def industries(self) -> tuple[str, ...]:
        return tuple(self.matrix["top3_by_industry"])


@lru_cache(maxsize=1)
def load_library() -> Library:
    return Library(
        catalog=_read_json("catalog.json"),
        archetypes=_read_json("archetypes.json"),
        matrix=_read_json("matrix.json"),
        recipes=_read_json("recipes.json"),
        copy_rules=_read_json("copy_rules.json"),
        qa_checklist=(LIBRARY_DIR / "qa_checklist.md").read_text(encoding="utf-8"),
        prompts={n: _read_prompt(n) for n in ("p1", "p2", "p2v2", "p3", "p5")},
    )


@lru_cache(maxsize=1)
def load_v2() -> V2Library:
    """Style DNA library (styles, palettes, type pairs, presets, voices) over the merged v1 + v2 catalog."""
    return style_dna.load_v2(LIBRARY_DIR, load_library().catalog)


@lru_cache(maxsize=1)
def load_library_v2() -> Library:
    """The v1 Library over the merged catalog, for v2 plans: every stage (P3 schemas, P5, content validation) must know
    the v2 layout ids. load_library() itself stays v1-only so the v1 prompt never offers ids its rules reject."""
    return replace(load_library(), catalog=load_v2().catalog, _schemas={})
