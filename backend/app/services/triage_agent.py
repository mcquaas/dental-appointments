"""
Triage: uses GPT when OPENAI_API_KEY is set, otherwise rule-based flow.
Responds in the user's language when lang is provided (es/en).
"""

from __future__ import annotations

from typing import Any

from app.services.openai_triage import get_next_from_gpt
from app.services.i18n_triage import get_message, translate_triage_reply

# Message keys for i18n (order must match flow steps)
_TRIAGE_MSG_KEYS = ["first_question", "how_long", "swelling_bleeding", "swelling_bleeding", "which_tooth"]

TRIAGE_FLOW = [
    {"key": "problem", "message_en": "What brings you in today? (e.g. pain, cleaning, cavity, emergency, other)", "options": None},
    {"key": "duration", "message_en": "How long have you had this problem? (e.g. less than 1 day, 1–3 days, more than a week)", "options": None},
    {"key": "swelling", "message_en": "Any swelling or bleeding? (e.g. yes, no)", "options": None},
    {"key": "bleeding", "message_en": "Is there any bleeding? (e.g. yes, no)", "options": None},
    {"key": "which_tooth", "message_en": "Which tooth or area hurts? (or type 'not sure')", "options": None},
]


def _msg(step: int, lang: str) -> str:
    """Get triage message for step in user language."""
    if step < len(_TRIAGE_MSG_KEYS):
        return get_message(_TRIAGE_MSG_KEYS[step], lang)
    return get_message("thank_you_book_short", lang)


def get_next_question(answers: dict, lang: str = "en") -> dict[str, Any]:
    # Try GPT first when configured (GPT can be instructed to respond in lang)
    gpt_out = get_next_from_gpt(answers, lang=lang)
    if gpt_out is not None:
        if lang != "en":
            gpt_out["message"] = translate_triage_reply(gpt_out.get("message", ""), lang)
        return gpt_out
    # Rule-based fallback
    step = len(answers)
    if step >= len(TRIAGE_FLOW):
        return {
            "message": get_message("thank_you_book_short", lang),
            "done": True,
        }
    item = TRIAGE_FLOW[step]
    return {
        "message": _msg(step, lang),
        "options": item.get("options"),
        "done": False,
    }


def classify_urgency(answers: dict) -> str:
    problem = (answers.get("q0") or "").lower()
    swelling = (answers.get("q2") or "").lower()
    if "emergency" in problem or (swelling == "yes" and "pain" in problem):
        return "emergency"
    if "pain" in problem or "tooth pain" in problem:
        return "urgent"
    if "cleaning" in problem or "cosmetic" in problem:
        return "cosmetic"
    return "normal"


def build_diagnosis(answers: dict) -> str:
    parts = []
    for i, item in enumerate(TRIAGE_FLOW):
        key = item["key"]
        val = answers.get(f"q{i}", "")
        if val:
            parts.append(f"{key}: {val}")
    return "; ".join(parts) if parts else "Preliminary triage completed."
