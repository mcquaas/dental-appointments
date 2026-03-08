"""Send WhatsApp messages via Twilio."""
from app.config import settings


def send_whatsapp(to_phone: str, body: str) -> bool:
    """Send a WhatsApp message. to_phone should be E.164 e.g. +15551234567. Returns True if sent."""
    sid = getattr(settings, "twilio_account_sid", None) or ""
    token = getattr(settings, "twilio_auth_token", None) or ""
    from_num = getattr(settings, "twilio_whatsapp_number", None) or ""
    if not sid or not token or not from_num:
        return False
    to_phone = to_phone.strip()
    if not to_phone.startswith("whatsapp:"):
        to_phone = f"whatsapp:{to_phone}"
    if not from_num.startswith("whatsapp:"):
        from_num = f"whatsapp:{from_num}"
    try:
        from twilio.rest import Client
        client = Client(sid, token)
        client.messages.create(from_=from_num, to=to_phone, body=body[:1600])
        return True
    except Exception:
        return False
