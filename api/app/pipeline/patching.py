"""Apply reviewer / lint patches to a {plan, content} document by JSON pointer.

Tokens are owned by tokens.resolve_tokens, and the archetype and theme are owned by the director
plus code, so a patch may never touch /tokens, /plan/theme or /plan/archetype. Every patched
document is re-validated by the caller; a patch that breaks validation is dropped, not applied.
"""
from __future__ import annotations

import copy
from typing import Any

PROTECTED_PREFIXES = ("/tokens", "/plan/theme", "/plan/archetype", "/plan/style")


class PatchRejected(ValueError):
    pass


def _tokens(pointer: str) -> list[str]:
    if not pointer.startswith("/"):
        raise PatchRejected(f"not a json pointer: {pointer!r}")
    return [t.replace("~1", "/").replace("~0", "~") for t in pointer[1:].split("/")]


def _is_protected(pointer: str) -> bool:
    return any(pointer == p or pointer.startswith(p + "/") for p in PROTECTED_PREFIXES)


def apply_patch(document: dict[str, Any], pointer: str, value: Any) -> dict[str, Any]:
    """Return a copy with `value` set at `pointer`. Existing path required, except a new key on an existing object.

    A dict value patched onto an existing dict is merged, so {"sample": true} can flag an item
    without restating it. A list value patched onto a longer list is a partial update and is
    overlaid by position (the tail is kept); a longer or equal list replaces it. A bare object
    cannot replace a list: which item it means is unknowable, so the patch is rejected.
    """
    if _is_protected(pointer):
        raise PatchRejected(f"{pointer} is owned by code and cannot be patched")
    keys = _tokens(pointer)
    out = copy.deepcopy(document)
    node: Any = out
    for k in keys[:-1]:
        node = _child(node, k, pointer)
    last = keys[-1]
    if isinstance(node, dict):
        node[last] = _merged(node.get(last), value, pointer)
    elif isinstance(node, list):
        index = _index(node, last, pointer)
        node[index] = _merged(node[index], value, pointer)
    else:
        raise PatchRejected(f"{pointer}: parent is not a container")
    return out


def _merged(current: Any, value: Any, pointer: str) -> Any:
    if isinstance(current, dict) and isinstance(value, dict):
        return {**current, **value}
    if isinstance(current, list):
        if not isinstance(value, list):
            raise PatchRejected(f"{pointer}: a list cannot be replaced by a {type(value).__name__}; send the whole list")
        if len(value) < len(current):
            return [_merged(old, new, pointer) for old, new in zip(current, value, strict=False)] + current[len(value):]
    return value


def _child(node: Any, key: str, pointer: str) -> Any:
    if isinstance(node, dict) and key in node:
        return node[key]
    if isinstance(node, list):
        return node[_index(node, key, pointer)]
    raise PatchRejected(f"{pointer}: no such path at {key!r}")


def _index(node: list[Any], key: str, pointer: str) -> int:
    if not key.isdigit() or int(key) >= len(node):
        raise PatchRejected(f"{pointer}: bad list index {key!r}")
    return int(key)
