"""Helpers for WhatsApp webhook: phone normalization, appointment lookup, intent detection."""

from datetime import date
import re
from typing import TYPE_CHECKING

from sqlalchemy import select
from app.models.database_models import AppointmentStatus

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession


def normalize_phone(phone: str) -> str:
    """Return digits only for comparison (e.g. +52 55 1234 -> 52551234)."""
    return re.sub(r"\D", "", phone or "")


# Keywords that suggest the user is asking about their appointment (EN/ES).
APPOINTMENT_QUESTION_KEYWORDS = [
    "cita", "appointment", "hora", "cuando", "cuándo", "reserva", "agenda",
    "mi cita", "tengo cita", "my appointment", "what time", "a qué hora",
    "a que hora", "cuándo es", "cuando es", "día de la cita", "dia de la cita",
    "fecha", "date", "reservation",
]


def is_appointment_question(text: str) -> bool:
    """True if the message looks like a request for appointment info."""
    if not text or len(text) > 200:
        return False
    lower = text.lower().strip()
    return any(kw in lower for kw in APPOINTMENT_QUESTION_KEYWORDS)


async def get_upcoming_appointment_for_phone(db: "AsyncSession", phone: str):
    """
    Return the next scheduled appointment for a patient whose phone matches (normalized).
    Returns (Appointment, Patient) or None.
    """
    from app.models import Appointment, Patient

    result = await db.execute(
        select(Appointment, Patient)
        .join(Patient, Appointment.patient_id == Patient.id)
        .where(
            Appointment.status == AppointmentStatus.SCHEDULED.value,
            Appointment.date >= date.today(),
        )
        .order_by(Appointment.date, Appointment.time)
    )
    rows = result.all()
    phone_norm = normalize_phone(phone)
    for apt, patient in rows:
        if normalize_phone(patient.phone) == phone_norm:
            return (apt, patient)
    return None
