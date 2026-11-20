"""Variation seed: FNV-1a over UTF-16 code units, exactly as the pack's lib/seed.ts (JS int32 maths)."""


def _int32(n: int) -> int:
    n &= 0xFFFFFFFF
    return n - 0x100000000 if n & 0x80000000 else n


def variation_seed(text: str) -> int:
    h = 2166136261
    units = text.encode("utf-16-le")
    for i in range(0, len(units), 2):
        code = units[i] | (units[i + 1] << 8)
        h = _int32(h ^ code)
        h = _int32(h * 16777619)
    return abs(h) % 100
