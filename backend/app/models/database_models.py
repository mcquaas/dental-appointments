from datetime import datetime, date, time
from typing import AsyncGenerator
from sqlalchemy import String, Text, Integer, DateTime, Date, Time, ForeignKey, JSON, Enum as SQLEnum
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from app.config import settings
import enum

if getattr(settings, "use_sqlite", False):
    _db_url = "sqlite+aiosqlite:///./dental.db"
else:
    _db_url = settings.database_url


class Base(DeclarativeBase):
    pass


class Urgency(str, enum.Enum):
    EMERGENCY = "emergency"
    URGENT = "urgent"
    NORMAL = "normal"
    COSMETIC = "cosmetic"


class AppointmentStatus(str, enum.Enum):
    SCHEDULED = "scheduled"
    CANCELLED = "cancelled"
    COMPLETED = "completed"
    NO_SHOW = "no_show"


class Patient(Base):
    __tablename__ = "patients"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    phone: Mapped[str] = mapped_column(String(50), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    age: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    triage_sessions: Mapped[list["TriageSession"]] = relationship(back_populates="patient")
    appointments: Mapped[list["Appointment"]] = relationship(back_populates="patient")


class TriageSession(Base):
    __tablename__ = "triage_sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    patient_id: Mapped[int | None] = mapped_column(ForeignKey("patients.id"), nullable=True)
    whatsapp_phone: Mapped[str | None] = mapped_column(String(50), nullable=True)  # e.g. +15551234567
    answers_json: Mapped[dict] = mapped_column(JSON, default=dict)
    urgency: Mapped[str | None] = mapped_column(String(20), nullable=True)
    diagnosis: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    patient: Mapped["Patient | None"] = relationship(back_populates="triage_sessions")
    appointments: Mapped[list["Appointment"]] = relationship(back_populates="triage")


class Appointment(Base):
    __tablename__ = "appointments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patients.id"), nullable=False)
    triage_id: Mapped[int | None] = mapped_column(ForeignKey("triage_sessions.id"), nullable=True)
    date: Mapped[date] = mapped_column(Date, nullable=False)
    time: Mapped[time] = mapped_column(Time, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default=AppointmentStatus.SCHEDULED.value)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    patient: Mapped["Patient"] = relationship(back_populates="appointments")
    triage: Mapped["TriageSession | None"] = relationship(back_populates="appointments")


class DentistSettings(Base):
    __tablename__ = "dentist_settings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    clinic_name: Mapped[str] = mapped_column(String(255), default="Dental Clinic")
    timezone: Mapped[str] = mapped_column(String(50), default="America/New_York")
    working_hours: Mapped[dict] = mapped_column(JSON, default=dict)  # {"mon": ["09:00", "17:00"], ...}
    slot_duration: Mapped[int] = mapped_column(Integer, default=30)  # minutes
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# Async engine and session
engine = create_async_engine(_db_url, echo=False, connect_args={} if "sqlite" not in _db_url else {"check_same_thread": False})
async_session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_factory() as session:
        yield session


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
