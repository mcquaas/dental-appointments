import logging
from fastapi import APIRouter, Request, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import get_async_session, TriageSession
from app.services.triage_agent import get_next_question
from app.services.twilio_whatsapp import send_whatsapp
from app.services.whatsapp_helpers import (
    get_upcoming_appointment_for_phone,
    is_appointment_question,
)
from app.services.lang_detect import detect_language
from app.services.i18n_triage import get_message
from app.config import settings

router = APIRouter()
logger = logging.getLogger(__name__)

# Sentinel urgency so this session is no longer "active" (one case per phone)
CLEARED_URGENCY = "cleared"


@router.post("/whatsapp")
async def whatsapp_webhook(
    request: Request,
    db: AsyncSession = Depends(get_async_session),
):
    try:
        # Twilio sends application/x-www-form-urlencoded
        form = await request.form()
        from_raw = form.get("From", "") or ""
        body_text = (form.get("Body", "") or "").strip()
        from_phone = from_raw.replace("whatsapp:", "").strip()

        if not from_phone or not body_text:
            return {"ok": True}

        lang = detect_language(body_text)

        # --- "clear" command: start a new case for this phone ---
        if body_text.strip().lower() == "clear":
            result = await db.execute(
                select(TriageSession)
                .where(
                    TriageSession.whatsapp_phone == from_phone,
                    TriageSession.urgency.is_(None),
                )
                .order_by(TriageSession.id.desc())
                .limit(1)
            )
            current = result.scalar_one_or_none()
            if current:
                current.urgency = CLEARED_URGENCY
            new_session = TriageSession(answers_json={}, whatsapp_phone=from_phone)
            db.add(new_session)
            await db.flush()
            first_step = get_next_question({}, lang=lang)
            await db.commit()
            reply = get_message("clear_done", lang) + first_step.get("message", get_message("first_question", lang))
            send_whatsapp(from_phone, reply)
            return {"ok": True}

        # --- If user is asking about their appointment, look it up by phone ---
        if is_appointment_question(body_text):
            upcoming = await get_upcoming_appointment_for_phone(db, from_phone)
            if upcoming:
                apt, _patient = upcoming
                date_str = apt.date.strftime("%d/%m/%Y")
                time_str = apt.time.strftime("%H:%M")
                if lang == "es":
                    reply = f"Tu cita está agendada el {date_str} a las {time_str}."
                else:
                    reply = f"Your appointment is scheduled for {date_str} at {time_str}."
            else:
                reply = "No tenemos una cita agendada para este número. ¿Quieres agendar una?" if lang == "es" else "We don't have an appointment for this number. Would you like to book one?"
            send_whatsapp(from_phone, reply)
            return {"ok": True}

        # --- One case per phone: latest incomplete session (urgency is None; "cleared" excluded) ---
        result = await db.execute(
            select(TriageSession)
            .where(
                TriageSession.whatsapp_phone == from_phone,
                TriageSession.urgency.is_(None),
            )
            .order_by(TriageSession.id.desc())
            .limit(1)
        )
        session = result.scalar_one_or_none()

        if not session:
            session = TriageSession(answers_json={}, whatsapp_phone=from_phone)
            db.add(session)
            await db.flush()

        answers = dict(session.answers_json)
        key = f"q{len(answers)}"
        answers[key] = body_text
        session.answers_json = answers

        next_step = get_next_question(answers, lang=lang)

        if next_step.get("done"):
            session.urgency = next_step.get("urgency") or "normal"
            session.diagnosis = next_step.get("diagnosis") or "Triage completed."
            await db.commit()
            reply = next_step.get("message", get_message("thank_you_book_short", lang))
            base = (getattr(settings, "app_base_url", "") or "http://localhost:3000").strip().rstrip("/")
            if not base.startswith("http://") and not base.startswith("https://"):
                base = "https://" + base
            book_url = f"{base}/chat?session_id={session.id}"
            reply += f"\n\n{get_message('reservar_cita', lang)}\n{book_url}"
        else:
            await db.commit()
            reply = next_step.get("message", get_message("first_question", lang))

        send_whatsapp(from_phone, reply)
        return {"ok": True}
    except Exception as e:
        logger.exception("WhatsApp webhook error: %s", e)
        return {"ok": True}
