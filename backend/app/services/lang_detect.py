"""Detect user language from message text (Spanish vs English)."""

import re

# Common Spanish words/patterns; if present, treat as Spanish
SPANISH_INDICATORS = re.compile(
    r"\b(hola|gracias|sí|si|no|qué|que|cuándo|cuando|dónde|donde|"
    r"cita|hora|reserva|agendar|tengo|mi |es mi|por favor|"
    r"dolor|limpieza|emergencia|otro|día|dias|sangrado|hinchazón|"
    r"á|é|í|ó|ú|ñ|¿|¡)\b",
    re.IGNORECASE,
)


def detect_language(text: str) -> str:
    """Return 'es' if text looks Spanish, else 'en'. Empty -> 'en'."""
    if not (text or "").strip():
        return "en"
    text = text.strip()
    if SPANISH_INDICATORS.search(text):
        return "es"
    # Optional: check for typical Spanish chars
    if re.search(r"[áéíóúñ¿¡]", text, re.IGNORECASE):
        return "es"
    return "en"
