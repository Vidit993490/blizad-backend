"""Phase 1 exit gate: the library data files agree with each other.

If one of these fails, the Design Director could be handed (or could pick) an ID that
cannot render, so this runs in CI on every change to app/library/.
"""
import json
from pathlib import Path

import pytest

LIBRARY = Path(__file__).resolve().parent.parent / "app" / "library"


def load(name: str) -> dict:
    return json.loads((LIBRARY / name).read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def catalog() -> dict:
    return load("catalog.json")


@pytest.fixture(scope="module")
def archetypes() -> dict:
    return load("archetypes.json")


@pytest.fixture(scope="module")
def matrix() -> dict:
    return load("matrix.json")


@pytest.fixture(scope="module")
def recipes() -> dict:
    return load("recipes.json")


def test_catalog_has_expected_size_and_families(catalog):
    assert len(catalog) == 53
    for entry_id, entry in catalog.items():
        for key in ("name", "component", "family", "archetypes", "props"):
            assert key in entry, f"{entry_id} missing {key}"


# The pack deliberately registers WORK-04 -> HeroCardFan (07-sections.md, WORK-04): one
# component serves a hero ID and a body-section ID. Any other shared component is a defect.
DOCUMENTED_ALIASES = {"WORK-04": "HERO-06"}


def test_catalog_components_are_unique_except_documented_aliases(catalog):
    by_component: dict[str, list[str]] = {}
    for entry_id, entry in catalog.items():
        by_component.setdefault(entry["component"], []).append(entry_id)
    shared = {name: ids for name, ids in by_component.items() if len(ids) > 1}
    assert shared == {"HeroCardFan": ["HERO-06", "WORK-04"]}
    assert catalog["WORK-04"]["props"] == "same as HERO-06"  # schema generator must resolve this reference


def test_all_eight_archetypes_are_complete(archetypes):
    assert len(archetypes) == 8
    required_tokens = {
        "bg", "bg-elev", "bg-elev-2", "fg", "fg-muted", "fg-subtle", "accent", "accent-fg",
        "inv-bg", "inv-fg", "inv-muted", "inv-elev", "r-sm", "r-md", "r-lg", "r-btn",
        "display-weight", "tracking-display", "leading-display", "display-case", "section-y",
    }
    for name, archetype in archetypes.items():
        assert required_tokens <= set(archetype["tokens"]), f"{name} missing tokens"
        assert len(archetype["fontPairs"]) == 2, f"{name} needs exactly 2 font pairs"
        assert archetype["accentOptions"], f"{name} has no accent options"
        assert set(archetype["allowed"]) == {"nav", "hero", "footer"}
        assert 0 <= archetype["motionDefault"] <= 3


def test_archetype_allowed_ids_exist_and_catalog_agrees(archetypes, catalog):
    for name, archetype in archetypes.items():
        for family, ids in archetype["allowed"].items():
            for entry_id in ids:
                assert entry_id in catalog, f"{name} allows unknown {entry_id}"
                # `family` is the pack's rhythm group (HERO-06 is "fan"), not the slot kind;
                # the slot kind is the ID prefix.
                assert entry_id.split("-")[0].lower() == family, f"{entry_id} is not a {family}"
                assert name in catalog[entry_id]["archetypes"], f"catalog disallows {entry_id} for {name}"


def test_matrix_covers_every_industry_with_valid_archetypes(matrix, archetypes):
    industries = matrix["top3_by_industry"]
    assert len(industries) == 24
    for industry, top3 in industries.items():
        assert len(top3) == 3 and len(set(top3)) == 3, industry
        assert all(name in archetypes for name in top3), industry
    assert set(matrix["personality_profiles"]) == set(archetypes)


def test_every_industry_maps_to_an_existing_recipe(matrix, recipes):
    assert set(matrix["top3_by_industry"]) <= set(recipes["industry_to_recipe"])
    for industry, recipe_ids in recipes["industry_to_recipe"].items():
        assert recipe_ids, industry
        for recipe_id in recipe_ids:
            assert recipe_id in recipes["recipes"], f"{industry} -> missing {recipe_id}"


def test_fintech_keeps_both_recipes(recipes):
    # pack: "fintech_finance (product)" -> R2, "(advisory)" -> R7. Director must see both.
    assert recipes["industry_to_recipe"]["fintech_finance"] == ["R2", "R7"]
    assert all(len(v) == 1 for k, v in recipes["industry_to_recipe"].items() if k != "fintech_finance")


def test_every_recipe_option_exists_in_catalog(recipes, catalog):
    assert len(recipes["recipes"]) == 12
    for recipe_id, recipe in recipes["recipes"].items():
        for slot in recipe["slots"]:
            assert slot["options"], f"{recipe_id}.{slot['slot']} has no options"
            for entry_id in slot["options"]:
                assert entry_id in catalog, f"{recipe_id}.{slot['slot']} -> unknown {entry_id}"


def test_every_recipe_can_be_built_for_its_top_archetypes(recipes, matrix, archetypes, catalog):
    """For each industry's first-choice archetype, every required slot needs a usable option.

    Chrome slots (nav/hero/footer): the archetype's own allowed list always applies (pack
    precedence rule), so it only needs to be non-empty. Body slots: at least one recipe
    option must be allowed for the archetype, otherwise the slot is unfillable.
    """
    for industry, recipe_ids in recipes["industry_to_recipe"].items():
        archetype_name = matrix["top3_by_industry"][industry][0]
        archetype = archetypes[archetype_name]
        for recipe_id in recipe_ids:
            for slot in recipes["recipes"][recipe_id]["slots"]:
                if slot["optional"]:
                    continue
                kind = slot["options"][0].split("-")[0].lower()
                if kind in archetype["allowed"]:
                    assert archetype["allowed"][kind], f"{archetype_name} allows no {kind}"
                    continue
                usable = [i for i in slot["options"] if archetype_name in catalog[i]["archetypes"]]
                assert usable, f"{industry}/{archetype_name}: slot '{slot['slot']}' unfillable"
