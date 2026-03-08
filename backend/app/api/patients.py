from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, EmailStr
from sqlalchemy import select
from app.models import get_async_session, Patient, TriageSession

router = APIRouter()


class CreatePatientRequest(BaseModel):
    name: str
    phone: str
    email: EmailStr
    age: int | None = None
    triage_session_id: int | None = None


class PatientResponse(BaseModel):
    id: int
    name: str
    phone: str
    email: str
    age: int | None

    class Config:
        from_attributes = True


@router.post("/create", response_model=PatientResponse)
async def create_patient(
    body: CreatePatientRequest,
    db: AsyncSession = Depends(get_async_session),
):
    patient = Patient(
        name=body.name,
        phone=body.phone,
        email=body.email,
        age=body.age,
    )
    db.add(patient)
    await db.flush()
    if body.triage_session_id:
        result = await db.execute(select(TriageSession).where(TriageSession.id == body.triage_session_id))
        triage_session = result.scalar_one_or_none()
        if triage_session:
            triage_session.patient_id = patient.id
    await db.commit()
    await db.refresh(patient)
    return patient
