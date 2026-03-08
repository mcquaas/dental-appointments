from datetime import date, time, timedelta
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from app.models import get_async_session, Appointment, Patient, DentistSettings
from app.models.database_models import AppointmentStatus

router = APIRouter()


class CreateAppointmentRequest(BaseModel):
    patient_id: int
    triage_id: int | None = None
    date: date
    time: str  # "HH:MM"
    notes: str | None = None


class AppointmentResponse(BaseModel):
    id: int
    patient_id: int
    date: date
    time: str
    status: str
    notes: str | None

    class Config:
        from_attributes = True


def time_to_str(t: time) -> str:
    return t.strftime("%H:%M")


def str_to_time(s: str) -> time:
    h, m = map(int, s.split(":"))
    return time(h, m)


@router.get("/availability")
async def get_availability(
    from_date: date,
    to_date: date | None = None,
    db: AsyncSession = Depends(get_async_session),
):
    to_date = to_date or from_date + timedelta(days=7)
    slots = []
    current = from_date
    while current <= to_date:
        if current.weekday() < 5:  # Mon–Fri
            for hour in range(9, 17):
                for minute in (0, 30):
                    slots.append({
                        "date": current.isoformat(),
                        "time": f"{hour:02d}:{minute:02d}",
                    })
        current += timedelta(days=1)
    return {"slots": slots}


@router.post("/create", response_model=AppointmentResponse)
async def create_appointment(
    body: CreateAppointmentRequest,
    db: AsyncSession = Depends(get_async_session),
):
    t = str_to_time(body.time)
    appointment = Appointment(
        patient_id=body.patient_id,
        triage_id=body.triage_id,
        date=body.date,
        time=t,
        status=AppointmentStatus.SCHEDULED.value,
        notes=body.notes,
    )
    db.add(appointment)
    await db.commit()
    await db.refresh(appointment)
    return AppointmentResponse(
        id=appointment.id,
        patient_id=appointment.patient_id,
        date=appointment.date,
        time=time_to_str(appointment.time),
        status=appointment.status,
        notes=appointment.notes,
    )


@router.post("/{appointment_id}/cancel")
async def cancel_appointment(
    appointment_id: int,
    db: AsyncSession = Depends(get_async_session),
):
    result = await db.execute(select(Appointment).where(Appointment.id == appointment_id))
    apt = result.scalar_one_or_none()
    if not apt:
        return {"ok": False, "error": "Not found"}
    apt.status = AppointmentStatus.CANCELLED.value
    await db.commit()
    return {"ok": True}


@router.get("/", response_model=list[AppointmentResponse])
async def list_appointments(
    from_date: date | None = None,
    to_date: date | None = None,
    db: AsyncSession = Depends(get_async_session),
):
    result = await db.execute(
        select(Appointment)
        .where(Appointment.status == AppointmentStatus.SCHEDULED.value)
        .order_by(Appointment.date, Appointment.time)
    )
    appointments = result.scalars().all()
    if from_date:
        appointments = [a for a in appointments if a.date >= from_date]
    if to_date:
        appointments = [a for a in appointments if a.date <= to_date]
    return [
        AppointmentResponse(
            id=a.id,
            patient_id=a.patient_id,
            date=a.date,
            time=time_to_str(a.time),
            status=a.status,
            notes=a.notes,
        )
        for a in appointments
    ]
