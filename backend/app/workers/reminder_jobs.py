from app.workers.celery_app import celery_app


@celery_app.task
def send_reminder_24h(appointment_id: int, phone: str, message: str) -> None:
    # In production: call WhatsApp API
    print(f"[Reminder 24h] appointment_id={appointment_id} phone={phone}: {message}")


@celery_app.task
def send_reminder_3h(appointment_id: int, phone: str, message: str) -> None:
    print(f"[Reminder 3h] appointment_id={appointment_id} phone={phone}: {message}")
