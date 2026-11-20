"""Parse the catalog's compact `props` notation into a typed tree, then into pydantic models.

Notation (see catalog.json):  { eyebrow, lead?, items: {title, icon}[4-6], cta: CTA }
  name            required string          name?        optional
  name: type      string | number | boolean | CTA | ImageSlot | { nested } | ImageSlot{...}
  type[a-b]       array with bounds        type[a|b]    array of exactly a or b      type[]  any length
  name(...)       human note, e.g. (<=9 words, *em*): kept as word limits, not enforced here
  "same as X-NN"  reference to another catalog entry
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, ValidationError, create_model


@dataclass(frozen=True)
class Node:
    kind: str  # "string" | "number" | "boolean" | "cta" | "image" | "object"
    fields: tuple[Field_, ...] = ()
    array: ArraySpec | None = None


@dataclass(frozen=True)
class ArraySpec:
    allowed_lengths: tuple[int, ...] | None = None  # exact lengths, e.g. (8, 12)
    min_len: int = 0
    max_len: int | None = None


@dataclass(frozen=True)
class Field_:
    name: str
    node: Node
    optional: bool = False
    max_words: int | None = None


class PropsSyntaxError(ValueError):
    pass


_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
_BASE_WORDS = {"string", "number", "boolean", "CTA", "ImageSlot"}
# The notation leaves a field untyped when it is a string. These three names are the only
# untyped fields in the catalog that are not (checked against all 53 entries).
_UNTYPED_FIELD_KINDS = {"sample": "boolean", "featured": "boolean", "decimals": "number"}


class _Parser:
    def __init__(self, text: str):
        self.s, self.i = text, 0

    def ws(self) -> None:
        while self.i < len(self.s) and self.s[self.i].isspace():
            self.i += 1

    def peek(self) -> str:
        self.ws()
        return self.s[self.i] if self.i < len(self.s) else ""

    def eat(self, ch: str) -> None:
        if self.peek() != ch:
            raise PropsSyntaxError(f"expected {ch!r} at {self.i}: ...{self.s[self.i:self.i + 25]!r}")
        self.i += 1

    def maybe(self, ch: str) -> bool:
        if self.peek() == ch:
            self.i += 1
            return True
        return False

    def parse_object_body(self) -> tuple[Field_, ...]:
        self.eat("{")
        fields: list[Field_] = []
        while self.peek() != "}":
            fields.append(self.parse_field())
            if not self.maybe(","):
                break
        self.eat("}")
        return tuple(fields)

    def parse_field(self) -> Field_:
        self.ws()
        m = _NAME.match(self.s, self.i)
        if not m:
            raise PropsSyntaxError(f"field name expected at {self.i}: {self.s[self.i:self.i + 25]!r}")
        name, self.i = m.group(0), m.end()
        optional = self.s[self.i : self.i + 1] == "?"
        if optional:
            self.i += 1
        note = self.parse_note()
        node = Node(_UNTYPED_FIELD_KINDS.get(name, "string"))
        if self.maybe(":"):
            node, type_note = self.parse_type()
            note = note or type_note
        return Field_(name, node, optional, _max_words(note))

    def parse_note(self) -> str:
        """Optional (...) annotation directly after a name or type; nesting-aware."""
        if self.s[self.i : self.i + 1] != "(":
            return ""
        depth, start = 0, self.i
        while self.i < len(self.s):
            depth += {"(": 1, ")": -1}.get(self.s[self.i], 0)
            self.i += 1
            if depth == 0:
                return self.s[start + 1 : self.i - 1]
        raise PropsSyntaxError("unclosed '('")

    def parse_type(self) -> tuple[Node, str]:
        if self.peek() == "{":
            node = Node("object", self.parse_object_body())
        else:
            self.ws()
            m = _NAME.match(self.s, self.i)
            if not m or m.group(0) not in _BASE_WORDS:
                raise PropsSyntaxError(f"unknown type at {self.i}: {self.s[self.i:self.i + 25]!r}")
            word, self.i = m.group(0), m.end()
            if word == "ImageSlot" and self.s[self.i : self.i + 1] == "{":
                self.parse_object_body()  # inline restatement of ImageSlot; the shared type wins
            node = Node({"CTA": "cta", "ImageSlot": "image"}.get(word, word))
        array = self.parse_array()
        note = self.parse_note()
        return (Node(node.kind, node.fields, array) if array else node), note

    def parse_array(self) -> ArraySpec | None:
        if self.s[self.i : self.i + 1] != "[":
            return None
        end = self.s.index("]", self.i)
        spec, self.i = self.s[self.i + 1 : end].strip(), end + 1
        if not spec:
            return ArraySpec()
        if "|" in spec:
            return ArraySpec(allowed_lengths=tuple(int(x) for x in spec.split("|")))
        if "-" in spec:
            low, high = spec.split("-")
            return ArraySpec(min_len=int(low), max_len=int(high))
        return ArraySpec(allowed_lengths=(int(spec),))


def _max_words(note: str) -> int | None:
    m = re.search(r"<=\s*(\d+)\s*words", note) or re.search(r"\d+-(\d+)\s*words", note)
    return int(m.group(1)) if m else None


def parse_props(text: str, catalog: dict[str, dict[str, Any]], _seen: tuple[str, ...] = ()) -> Node:
    text = text.strip()
    ref = re.fullmatch(r"same as ([A-Z]+-\d+)", text)
    if ref:
        target = ref.group(1)
        if target in _seen or target not in catalog:
            raise PropsSyntaxError(f"bad reference {target}")
        return parse_props(catalog[target]["props"], catalog, _seen + (target,))
    parser = _Parser(text)
    fields = parser.parse_object_body()
    parser.ws()
    if parser.i != len(text):
        raise PropsSyntaxError(f"trailing text at {parser.i}: {text[parser.i:parser.i + 25]!r}")
    return Node("object", fields)


# ---------------------------------------------------------------- pydantic models

_STRICT = ConfigDict(extra="forbid", coerce_numbers_to_str=True)


class ImageSlotModel(BaseModel):
    model_config = _STRICT
    src: str | None = None
    alt: str
    image_prompt: str | None = None
    sample: bool | None = None


class CtaModel(BaseModel):
    model_config = _STRICT
    label: str
    href: str


def _python_type(node: Node, path: str) -> Any:
    if node.kind == "string":
        base: Any = str
    elif node.kind == "number":
        base = float
    elif node.kind == "boolean":
        base = bool
    elif node.kind == "cta":
        base = CtaModel
    elif node.kind == "image":
        base = ImageSlotModel
    else:
        base = _object_model(node.fields, path)
    return list[base] if node.array else base


def _object_model(fields: tuple[Field_, ...], path: str) -> type[BaseModel]:
    spec: dict[str, Any] = {}
    for f in fields:
        py = _python_type(f.node, f"{path}_{f.name}")
        if f.node.array and not f.optional:
            a = f.node.array
            default = Field(..., min_length=a.min_len, max_length=a.max_len)
            if a.allowed_lengths:
                default = Field(..., min_length=min(a.allowed_lengths), max_length=max(a.allowed_lengths))
            spec[f.name] = (py, default)
        elif f.optional:
            spec[f.name] = (py | None, None)
        else:
            spec[f.name] = (py, ...)
    # `sample` is the flag the copywriter sets on invented facts; allow it everywhere it is meaningful.
    spec.setdefault("sample", (bool | None, None))
    return create_model(f"M_{path}", __config__=_STRICT, **spec)


def check_array_lengths(node: Node, value: Any, path: str = "") -> list[str]:
    """Exact-length rules ([8|12], [3]) that min/max alone cannot express."""
    problems: list[str] = []
    if node.array and isinstance(value, list):
        a = node.array
        if a.allowed_lengths and len(value) not in a.allowed_lengths:
            problems.append(f"{path or 'root'}: length {len(value)} not in {list(a.allowed_lengths)}")
    if node.kind == "object":
        for item in value if node.array and isinstance(value, list) else [value]:
            if not isinstance(item, dict):
                continue
            for f in node.fields:
                if f.name in item and item[f.name] is not None:
                    problems += check_array_lengths(f.node, item[f.name], f"{path}.{f.name}".lstrip("."))
    return problems


class SectionSchema:
    """Everything the pipeline needs to know about one catalog entry's content."""

    def __init__(self, entry_id: str, catalog: dict[str, dict[str, Any]]):
        self.entry_id = entry_id
        self.tree = parse_props(catalog[entry_id]["props"], catalog)
        self.model = _object_model(self.tree.fields, entry_id.replace("-", "_"))

    def validate(self, data: Any) -> tuple[BaseModel | None, list[str]]:
        """Return (model, problems). Problems are short strings suitable for the retry prompt."""
        problems: list[str] = []
        try:
            parsed = self.model.model_validate(data)
        except ValidationError as exc:
            return None, [f"{'.'.join(str(p) for p in e['loc']) or 'root'}: {e['msg']}" for e in exc.errors()]
        problems += check_array_lengths(self.tree, data)
        return (None if problems else parsed), problems
