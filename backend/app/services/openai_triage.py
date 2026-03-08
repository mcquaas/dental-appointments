"""
GPT-powered dental triage. Uses conversation history and returns next message or completion with urgency/diagnosis.
"""
from __future__ import annotations

import json
import re
from typing import Any

from app.config import settings

SYSTEM_PROMPT = """You are a dental triage assistant. You may ask AT MOST 3 questions total. After 3 patient responses you MUST end triage.

Your 3 questions must be:
1) What brings you in today? (e.g. pain, cleaning, cavity, emergency, other)
2) How long, and any swelling or bleeding? (short answer)
3) Which tooth or area? (or "not sure") — then STOP and end triage.

Rules:
- One short question per message. Never repeat a question.
- Always respond in the SAME language as the user's last message (if they write in Spanish, reply in Spanish; if in English, reply in English). Keep questions as examples (e.g. ...).
- After the patient has given 3 answers, you MUST reply with exactly this on a single line:
TRIAGE_END|urgency|diagnosis_summary

Where urgency is one of: emergency, urgent, normal, cosmetic
And diagnosis_summary is one short line for the dentist (e.g. "Tooth pain, upper left, swelling").

If you already have 2 or 3 answers, do NOT ask another question — reply with TRIAGE_END|urgency|diagnosis_summary immediately."""


def _client():
    try:
        from openai import OpenAI
    except ImportError:
        return None
    key = getattr(settings, "openai_api_key", None) or ""
    if not key or key == "your-openai-api-key":
        return None
    return OpenAI(api_key=key)


def _urgency_from_answers(answers: list[str]) -> str:
    """Classify urgency from answer texts (fallback when we force done at 3)."""
    text = " ".join(a.lower() for a in answers)
    if "emergency" in text or ("swelling" in text and "pain" in text) or "bleeding" in text and "yes" in text:
        return "urgent"
    if "pain" in text:
        return "urgent"
    if "cleaning" in text or "cosmetic" in text:
        return "cosmetic"
    return "normal"


def get_next_from_gpt(answers: dict[str, str], lang: str = "en") -> dict[str, Any] | None:
    """
    Call GPT with current answers. Max 3 questions then force booking.
    Returns { message, options, done, urgency?, diagnosis? }.
    """
    client = _client()
    if not client:
        return None

    ordered = sorted((k, v) for k, v in answers.items() if re.match(r"q\d+", k))
    ordered.sort(key=lambda x: int(re.match(r"q(\d+)", x[0]).group(1)))
    answer_list = [v for _, v in ordered]
    n = len(answer_list)

    # Hard cap: after 3 answers, always end triage (no more questions)
    if n >= 3:
        urgency = _urgency_from_answers(answer_list)
        summary = "; ".join(answer_list[:3])[:200]
        return {
            "message": "Gracias. Con esa información podemos agendar. Indica nombre, teléfono y correo para continuar al booking.",
            "options": None,
            "done": True,
            "urgency": urgency,
            "diagnosis": summary or "Triage completado.",
        }

    history = " ".join(f"{i+1}) {v}" for i, (k, v) in enumerate(ordered))
    lang_hint = "Respond in Spanish." if lang == "es" else "Respond in English."
    if not history:
        user_content = f"Patient wants to start. Ask your FIRST question only (what brings you in today?). {lang_hint}"
    else:
        last_answer = ordered[-1][1] if ordered else ""
        user_content = f"Responses so far ({n}/3): {history}. Latest: \"{last_answer}\". You have asked {n} question(s). If n<3 ask exactly ONE more. If n>=2 or user clearly answered, reply TRIAGE_END|urgency|diagnosis_summary now. {lang_hint}"

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_content},
    ]

    try:
        resp = client.chat.completions.create(
            model=getattr(settings, "openai_model", "gpt-4o-mini") or "gpt-4o-mini",
            messages=messages,
            max_tokens=300,
            temperature=0.3,
        )
        text = (resp.choices[0].message.content or "").strip()
    except Exception:
        return None

    # Check for end marker
    if "TRIAGE_END|" in text:
        line = [l for l in text.split("\n") if "TRIAGE_END|" in l]
        if line:
            parts = line[0].split("|", 2)
            if len(parts) >= 3:
                urgency = parts[1].strip().lower()[:20]
                diagnosis = parts[2].strip()[:500]
                for u in ("emergency", "urgent", "normal", "cosmetic"):
                    if u in urgency:
                        urgency = u
                        break
                else:
                    urgency = "normal"
                return {
                    "message": "Thank you. We have enough information. Please provide your name, phone and email to book an appointment.",
                    "options": None,
                    "done": True,
                    "urgency": urgency,
                    "diagnosis": diagnosis or "Preliminary triage completed.",
                }

    # Remove any stray TRIAGE_END line and use as next message
    next_msg = "\n".join(l for l in text.split("\n") if "TRIAGE_END|" not in l).strip() or "What can I help you with today?"
    # Optionally suggest quick replies (GPT might include "Options: A, B, C" - we could parse; for now no options)
    return {
        "message": next_msg,
        "options": None,
        "done": False,
    }
