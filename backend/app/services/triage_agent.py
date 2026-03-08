"""
Triage: uses GPT when OPENAI_API_KEY is set, otherwise rule-based flow.
"""

from __future__ import annotations

from typing import Any

from app.services.openai_triage import get_next_from_gpt

TRIAGE_FLOW = [
    {
        "key": "problem",
        "message": "What is your dental problem?",
        "options": ["Tooth pain", "Cleaning", "Cavity", "Emergency", "Other"],
    },
    {
        "key": "duration",
        "message": "How long have you had this problem?",
        "options": ["Less than 1 day", "1-3 days", "More than a week", "Not applicable"],
    },
    {
        "key": "swelling",
        "message": "Is there any swelling?",
        "options": ["Yes", "No"],
    },
    {
        "key": "bleeding",
        "message": "Is there any bleeding?",
        "options": ["Yes", "No"],
    },
    {
        "key": "which_tooth",
        "message": "Which tooth or area hurts? (or type 'not sure')",
        "options": None,  # free text
    },
]


def get_next_question(answers: dict) -> dict[str, Any]:
    # Try GPT first when configured
    gpt_out = get_next_from_gpt(answers)
    if gpt_out is not None:
        return gpt_out
    # Rule-based fallback
    step = len(answers)
    if step >= len(TRIAGE_FLOW):
        return {
            "message": "Thank you. We have enough information. Please provide your name, phone and email to book an appointment.",
            "done": True,
        }
    item = TRIAGE_FLOW[step]
    return {
        "message": item["message"],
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
