import logging
from fastapi import APIRouter, Request, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import get_async_session, TriageSession
from app.services.triage_agent import get_next_question
from app.services.twilio_whatsapp import send_whatsapp
from app.config import settings

router = APIRouter()
logger = logging.getLogger(__name__)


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

        # Find latest triage session for this phone that is not yet completed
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

        next_step = get_next_question(answers)

        if next_step.get("done"):
            session.urgency = next_step.get("urgency") or "normal"
            session.diagnosis = next_step.get("diagnosis") or "Triage completed."
            await db.commit()
            reply = next_step.get("message", "Triage complete.")
            base = (getattr(settings, "app_base_url", "") or "http://localhost:3000").strip().rstrip("/")
            if not base.startswith("http://") and not base.startswith("https://"):
                base = "https://" + base
            book_url = f"{base}/chat?session_id={session.id}"
            reply += f"\n\nReservar cita (tap the link):\n{book_url}"
        else:
            await db.commit()
            reply = next_step.get("message", "How can I help you?")

        send_whatsapp(from_phone, reply)
        return {"ok": True}
    except Exception as e:
        logger.exception("WhatsApp webhook error: %s", e)
        return {"ok": True}
