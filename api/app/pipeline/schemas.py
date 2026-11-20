"""Pydantic models for the three LLM outputs: Brief (P1), Plan (P2) and Content (P3).

Brief and Plan are fixed shapes. Content has no fixed shape: it is validated section by
section against the catalog's `props` notation through `SectionSchema`.
"""
from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator

from app.pipeline.color import hex_to_rgb
from app.pipeline.library import Library, load_library

ARCHETYPE_IDS = (
    "A_NEON_NOIR", "B_CINEMATIC", "C_RAW_WIRE", "D_MEGA_TYPE",
    "E_LUXE_SERIF", "F_SPATIAL_GLOW", "G_EDITORIAL_LIGHT", "H_SWISS_PREMIUM",
)
ArchetypeId = Literal[
    "A_NEON_NOIR", "B_CINEMATIC", "C_RAW_WIRE", "D_MEGA_TYPE",
    "E_LUXE_SERIF", "F_SPATIAL_GLOW", "G_EDITORIAL_LIGHT", "H_SWISS_PREMIUM",
]
Surface = Literal["base", "elevated", "inverse", "accent"]
Score = Field(ge=1, le=5)


class Personality(BaseModel):
    energy: int = Score
    luxury: int = Score
    playfulness: int = Score
    tech: int = Score
    trust: int = Score


class Contact(BaseModel):
    email: str | None = None
    phone: str | None = None
    address: str | None = None


class ProvidedContent(BaseModel):
    services: list[str] = []
    stats: list[str] = []
    clients: list[str] = []
    testimonials: list[str] = []
    locations: list[str] = []
    contact: Contact = Contact()


class Assets(BaseModel):
    logo: bool = False
    images: bool = False
    video: bool = False


class Brief(BaseModel):
    business_name: str = Field(min_length=1)
    one_liner: str
    industry: str
    sub_industry: str = ""
    audience: str
    primary_goal: Literal["leads", "sales", "bookings", "signups", "portfolio", "awareness", "donations"]
    primary_cta: str = Field(min_length=1)
    personality: Personality
    tone_words: list[str] = []
    mode_preference: Literal["dark", "light", "any"] = "any"
    brand_colors: list[str] = []
    pages: list[str] = Field(min_length=1)
    provided_content: ProvidedContent = ProvidedContent()
    assets: Assets = Assets()
    style_hints: list[str] = []
    assumptions: list[str] = []

    @field_validator("industry")
    @classmethod
    def _known_industry(cls, value: str) -> str:
        if value not in load_library().industries:
            raise ValueError(f"industry must be one of the allowed keys, got {value!r}")
        return value

    @field_validator("brand_colors")
    @classmethod
    def _hex_colours(cls, values: list[str]) -> list[str]:
        out = []
        for v in values:
            hex_to_rgb(v)  # raises ValueError on anything that is not a 3/6-digit hex
            h = v.lstrip("#")
            out.append("#" + (h if len(h) == 6 else "".join(c * 2 for c in h)).upper())
        return out


class NavChoice(BaseModel):
    id: str
    cta_label: str


class FooterChoice(BaseModel):
    id: str


class PlanSection(BaseModel):
    key: str = Field(pattern=r"^[a-z][a-z0-9_]*$")
    id: str
    surface: Surface = "base"
    intent: str = ""


class PlanPage(BaseModel):
    slug: str = Field(pattern=r"^/[a-z0-9\-/]*$")
    title: str
    sections: list[PlanSection] = Field(min_length=1)


class Theme(BaseModel):
    accent: str
    accent_2: str | None = None
    font_pair: Literal[0, 1]
    motion_level: Literal[0, 1, 2, 3]
    mode: Literal["dark", "light"]


class Plan(BaseModel):
    reasoning: str = ""
    archetype: ArchetypeId
    theme: Theme
    nav: NavChoice
    footer: FooterChoice
    pages: list[PlanPage] = Field(min_length=1)
    # Style DNA (style_dna.DNA.to_json()) on v2 plans; None on v1 plans. Set by code, never by the LLM or a review patch.
    style: dict[str, Any] | None = None

    def section_ids(self) -> dict[str, str]:
        """key -> catalog id for every piece of content P3 must write (nav and footer included)."""
        found = {"nav": self.nav.id, "footer": self.footer.id}
        for page in self.pages:
            for s in page.sections:
                found[s.key] = s.id
        return found


def validate_content(plan: Plan, content: Any, lib: Library) -> tuple[dict[str, Any] | None, list[str]]:
    """Check P3 output against the prop schema of every section in the plan.

    Returns (clean content, []) or (None, problems). Problems are short and path-prefixed so they
    can be pasted into the retry prompt.
    """
    if not isinstance(content, dict):
        return None, ["root: expected a json object keyed by section key"]
    expected = plan.section_ids()
    problems = [f"{k}: missing" for k in expected if k not in content]
    problems += [f"{k}: not a section key in the plan" for k in content if k not in expected]
    clean: dict[str, Any] = {}
    for key, entry_id in expected.items():
        if key not in content:
            continue
        model, issues = lib.schema(entry_id).validate(content[key])
        problems += [f"{key} ({entry_id}).{i}" for i in issues]
        if model is not None:
            clean[key] = model.model_dump(mode="json", exclude_none=True)
    return (None, problems) if problems else (clean, [])
