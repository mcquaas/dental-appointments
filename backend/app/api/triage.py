from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from app.models import get_async_session, TriageSession
from app.services.triage_agent import get_next_question, classify_urgency, build_diagnosis
from app.services.lang_detect import detect_language

router = APIRouter()


class TriageStartResponse(BaseModel):
    session_id: int
    message: str
    options: list[str] | None = None


class TriageAnswerRequest(BaseModel):
    session_id: int
    answer: str | int


class TriageAnswerResponse(BaseModel):
    message: str
    options: list[str] | None = None
    done: bool = False
    urgency: str | None = None
    diagnosis: str | None = None


@router.post("/start", response_model=TriageStartResponse)
async def start_triage(
    db: AsyncSession = Depends(get_async_session),
    lang: str | None = Query(None, description="Preferred language: en or es"),
):
    session = TriageSession(answers_json={})
    db.add(session)
    await db.commit()
    await db.refresh(session)
    lang = (lang or "en").lower() if lang else "en"
    if lang not in ("es", "en"):
        lang = "en"
    first = get_next_question(session.answers_json, lang=lang)
    return TriageStartResponse(
        session_id=session.id,
        message=first["message"],
        options=first.get("options"),
    )


@router.post("/answer", response_model=TriageAnswerResponse)
async def answer_triage(
    body: TriageAnswerRequest,
    db: AsyncSession = Depends(get_async_session),
):
    result = await db.execute(select(TriageSession).where(TriageSession.id == body.session_id))
    session = result.scalar_one_or_none()
    if not session:
        return TriageAnswerResponse(message="Session not found.", done=True)
    answers = dict(session.answers_json)
    answer_text = str(body.answer).strip()
    key = f"q{len(answers)}"
    answers[key] = answer_text
    session.answers_json = answers
    lang = detect_language(answer_text)
    next_step = get_next_question(answers, lang=lang)
    if next_step.get("done"):
        urgency = next_step.get("urgency") or classify_urgency(answers)
        diagnosis = next_step.get("diagnosis") or build_diagnosis(answers)
        session.urgency = urgency
        session.diagnosis = diagnosis
        await db.commit()
        return TriageAnswerResponse(
            message=next_step["message"],
            done=True,
            urgency=urgency,
            diagnosis=diagnosis,
        )
    await db.commit()
    return TriageAnswerResponse(
        message=next_step["message"],
        options=next_step.get("options"),
        done=False,
    )
