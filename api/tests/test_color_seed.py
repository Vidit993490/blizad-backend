"""Python ports must agree with the pack's TypeScript algorithms (golden values from tools/gen_golden.mjs)."""
import json
from pathlib import Path

import pytest

from app.pipeline.color import contrast, ensure_contrast, lightness, readable_on
from app.pipeline.seed import variation_seed

GOLDEN = json.loads((Path(__file__).parent / "golden" / "color_seed.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("text,expected", GOLDEN["seed"])
def test_seed_matches_pack_algorithm(text, expected):
    assert variation_seed(text) == expected


def test_seed_is_in_range_and_deterministic():
    assert all(0 <= variation_seed(f"brand {i}") < 100 for i in range(500))
    assert variation_seed("same") == variation_seed("same")


def test_seed_spreads_across_both_halves():
    seeds = [variation_seed(f"Business {i}") for i in range(400)]
    low = sum(s < 50 for s in seeds)
    assert 120 < low < 280  # picks between top-2 candidates must not be lopsided


@pytest.mark.parametrize("a,b,expected", GOLDEN["contrast"])
def test_contrast_matches_pack(a, b, expected):
    assert contrast(a, b) == pytest.approx(expected, rel=1e-9)


@pytest.mark.parametrize("bg,expected", GOLDEN["readable"])
def test_readable_on_matches_pack(bg, expected):
    assert readable_on(bg).upper() == expected.upper()


@pytest.mark.parametrize("accent,bg,expected", GOLDEN["ensure"])
def test_ensure_contrast_matches_pack(accent, bg, expected):
    assert ensure_contrast(accent, bg).upper() == expected.upper()


def test_known_values_and_errors():
    assert contrast("#000000", "#FFFFFF") == pytest.approx(21.0)
    assert lightness("#000000") == 0 and lightness("#FFFFFF") == 1
    with pytest.raises(ValueError):
        contrast("#12", "#FFF")
