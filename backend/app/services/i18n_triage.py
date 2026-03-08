"""Translate triage messages to user language (EN/ES). Messages are examples; we respond in the user's language."""

TRIAGE_MESSAGES: dict[str, dict[str, str]] = {
    "en": {
        "first_question": "What brings you in today? (e.g. pain, cleaning, cavity, emergency, other)",
        "how_long": "How long have you had this problem? (e.g. less than 1 day, 1–3 days, more than a week)",
        "swelling_bleeding": "Any swelling or bleeding? (e.g. yes, no)",
        "which_tooth": "Which tooth or area hurts? (or type 'not sure')",
        "thank_you_book": "Thank you. We have enough information. Please provide your name, phone and email to book an appointment.",
        "thank_you_book_short": "Thank you. We have enough information. Please provide your name, phone and email to book.",
        "clear_done": "Session cleared. ",
        "book_link": "Book your appointment (tap the link):",
        "reservar_cita": "Book your appointment (tap the link):",
    },
    "es": {
        "first_question": "¿Qué te trae hoy? (ej. dolor, limpieza, caries, emergencia, otro)",
        "how_long": "¿Desde hace cuánto tienes el problema? (ej. menos de 1 día, 1–3 días, más de una semana)",
        "swelling_bleeding": "¿Hay hinchazón o sangrado? (ej. sí, no)",
        "which_tooth": "¿Qué diente o zona te duele? (o escribe 'no sé')",
        "thank_you_book": "Gracias. Con esa información podemos agendar. Indica nombre, teléfono y correo para continuar al booking.",
        "thank_you_book_short": "Gracias. Con esa información podemos agendar. Indica nombre, teléfono y correo para continuar.",
        "clear_done": "Caso reiniciado. ",
        "book_link": "Reservar cita (toca el enlace):",
        "reservar_cita": "Reservar cita (toca el enlace):",
    },
}


def get_message(key: str, lang: str) -> str:
    """Get message by key; fallback to English if key or lang missing."""
    if lang not in TRIAGE_MESSAGES:
        lang = "en"
    return TRIAGE_MESSAGES.get(lang, TRIAGE_MESSAGES["en"]).get(key) or TRIAGE_MESSAGES["en"].get(key, key)


def translate_triage_reply(english_message: str, lang: str) -> str:
    """Map common English triage phrases to the target language."""
    if lang == "en":
        return english_message
    lower = (english_message or "").strip().lower()
    if "what brings you in" in lower or "what is your dental problem" in lower:
        return get_message("first_question", lang)
    if "how long" in lower and ("problem" in lower or "had" in lower):
        return get_message("how_long", lang)
    if "swelling" in lower and "bleeding" in lower:
        return get_message("swelling_bleeding", lang)
    if "which tooth" in lower or "which tooth or area" in lower:
        return get_message("which_tooth", lang)
    if "thank you" in lower and ("enough information" in lower or "name, phone" in lower):
        return get_message("thank_you_book_short", lang)
    return english_message
