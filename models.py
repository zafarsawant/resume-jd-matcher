from __future__ import annotations
from typing import List, Literal, Optional
from pydantic import BaseModel, field_validator


class ResumeInput(BaseModel):
    text: str
    page_count: int

    @field_validator("page_count")
    @classmethod
    def check_pages(cls, v: int) -> int:
        if v > 2:
            raise ValueError(f"Resume must be 2 pages or fewer (got {v})")
        return v


class JDInput(BaseModel):
    text: str
    source: Literal["url", "file", "paste"]
    source_url: Optional[str] = None
    page_count: Optional[int] = None

    @field_validator("page_count")
    @classmethod
    def check_pages(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and v > 2:
            raise ValueError(f"JD must be 2 pages or fewer (got {v})")
        return v

    @field_validator("text")
    @classmethod
    def check_min_words(cls, v: str) -> str:
        if len(v.split()) < 50:
            raise ValueError(
                "Job description appears too short (under 50 words). "
                "Please provide a more complete job description."
            )
        return v


class MatchInput(BaseModel):
    resume: ResumeInput
    jd: JDInput


class DimensionScores(BaseModel):
    skills_match: int
    experience_level: int
    keywords: int
    education: int
    seniority_fit: int


class Gap(BaseModel):
    type: Literal[
        "missing_skill",
        "weak_experience",
        "missing_keyword",
        "overqualified",
        "underqualified",
    ]
    severity: Literal["critical", "moderate", "minor"]
    description: str
    jd_quote: str  # required — no hallucinated gaps


class Suggestion(BaseModel):
    section: Literal["Experience", "Skills", "Summary", "Education"]
    current_text: Optional[str] = None  # None when section doesn't exist yet
    suggested_text: str
    rationale: str


class MatchOutput(BaseModel):
    overall_score: int
    recommendation: Literal["apply", "maybe", "skip"]
    overqualification_warning: bool
    dimension_scores: DimensionScores
    gaps: List[Gap]         # sorted critical → moderate → minor
    suggestions: List[Suggestion]
    summary: str
    cover_letter: str       # ≤ 500 characters
