from __future__ import annotations
import json
import os
from pathlib import Path

import anthropic
from dotenv import load_dotenv

from models import DimensionScores, Gap, MatchInput, MatchOutput, Suggestion

load_dotenv()

_PROMPT_PATH = Path(__file__).parent / "prompts" / "match_prompt.txt"
_RAW_PROMPT = _PROMPT_PATH.read_text(encoding="utf-8")

_CLIENT = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
_MODEL = "claude-sonnet-4-6"

_SEVERITY_ORDER = {"critical": 0, "moderate": 1, "minor": 2}

_OUTPUT_SCHEMA = {
    "type": "object",
    "required": [
        "overall_score", "recommendation", "overqualification_warning",
        "dimension_scores", "gaps", "suggestions", "summary", "cover_letter",
    ],
    "properties": {
        "overall_score": {"type": "integer", "minimum": 0, "maximum": 100},
        "recommendation": {"type": "string", "enum": ["apply", "maybe", "skip"]},
        "overqualification_warning": {"type": "boolean"},
        "dimension_scores": {
            "type": "object",
            "required": ["skills_match", "experience_level", "keywords", "education", "seniority_fit"],
            "properties": {
                "skills_match":      {"type": "integer", "minimum": 0, "maximum": 100},
                "experience_level":  {"type": "integer", "minimum": 0, "maximum": 100},
                "keywords":          {"type": "integer", "minimum": 0, "maximum": 100},
                "education":         {"type": "integer", "minimum": 0, "maximum": 100},
                "seniority_fit":     {"type": "integer", "minimum": 0, "maximum": 100},
            },
        },
        "gaps": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["type", "severity", "description", "jd_quote"],
                "properties": {
                    "type":        {"type": "string", "enum": ["missing_skill", "weak_experience", "missing_keyword", "overqualified", "underqualified"]},
                    "severity":    {"type": "string", "enum": ["critical", "moderate", "minor"]},
                    "description": {"type": "string"},
                    "jd_quote":    {"type": "string"},
                },
            },
        },
        "suggestions": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["section", "suggested_text", "rationale"],
                "properties": {
                    "section":        {"type": "string", "enum": ["Experience", "Skills", "Summary", "Education"]},
                    "current_text":   {"type": ["string", "null"]},
                    "suggested_text": {"type": "string"},
                    "rationale":      {"type": "string"},
                },
            },
        },
        "summary":      {"type": "string"},
        "cover_letter": {"type": "string", "maxLength": 500},
    },
}


def _build_messages(resume_text: str, jd_text: str) -> list[dict]:
    parts = _RAW_PROMPT.split("USER:")
    system_text = parts[0].replace("SYSTEM:", "").strip()
    user_template = parts[1].strip()
    user_text = user_template.replace("{resume_text}", resume_text).replace("{jd_text}", jd_text)
    return [
        {"role": "user", "content": user_text},
    ], system_text


def match(input_data: MatchInput) -> MatchOutput:
    messages, system_text = _build_messages(input_data.resume.text, input_data.jd.text)

    response = _CLIENT.messages.create(
        model=_MODEL,
        max_tokens=2048,
        system=system_text,
        messages=messages,
        tools=[{
            "name": "match_result",
            "description": "Structured resume vs JD match result",
            "input_schema": _OUTPUT_SCHEMA,
        }],
        tool_choice={"type": "tool", "name": "match_result"},
    )

    tool_use = next(b for b in response.content if b.type == "tool_use")
    raw: dict = tool_use.input

    # Enforce cover letter length
    if len(raw.get("cover_letter", "")) > 500:
        raw["cover_letter"] = raw["cover_letter"][:497] + "..."

    # Sort gaps by severity
    raw["gaps"].sort(key=lambda g: _SEVERITY_ORDER.get(g["severity"], 99))

    return MatchOutput(
        overall_score=raw["overall_score"],
        recommendation=raw["recommendation"],
        overqualification_warning=raw["overqualification_warning"],
        dimension_scores=DimensionScores(**raw["dimension_scores"]),
        gaps=[Gap(**g) for g in raw["gaps"]],
        suggestions=[Suggestion(**s) for s in raw["suggestions"]],
        summary=raw["summary"],
        cover_letter=raw["cover_letter"],
    )
