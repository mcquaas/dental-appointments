# Local setup & run

## Option A: With Docker (PostgreSQL + Redis)

1. Start infrastructure:
   ```bash
   docker compose up -d
   ```
2. Backend: use PostgreSQL (default). Create `backend/.env` with:
   ```
   # Leave USE_SQLITE unset or false
   CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
   ```
3. Run backend and frontend as below.

## Option B: Without Docker (SQLite, no Redis)

1. In `backend/.env` set:
   ```
   USE_SQLITE=true
   CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
   ```
2. Run backend and frontend as below.

## Run backend

```bash
cd backend
uv venv
uv sync
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Run frontend

```bash
cd frontend
npm install
npm run dev
```

- App: http://localhost:3000  
- API: http://localhost:8000  
- API docs: http://localhost:8000/docs  

## OpenAI (GPT triage)

Set in `backend/.env`:

- `OPENAI_API_KEY` – when set, the chat triage uses GPT instead of rule-based flow.
- `OPENAI_MODEL` – optional (default: `gpt-4o-mini`).

## Twilio WhatsApp

1. In `backend/.env` set:
   - `TWILIO_ACCOUNT_SID`
   - `TWILIO_AUTH_TOKEN`
   - `TWILIO_WHATSAPP_NUMBER` (e.g. `+17199744155`)
   - `APP_BASE_URL` – public URL of your app (for the “book here” link in WhatsApp).

2. Expose your backend to the internet (e.g. ngrok):
   ```bash
   ngrok http 8000
   ```
   Use the `https://` URL as `APP_BASE_URL` and for the webhook below.

3. In Twilio Console → Messaging → Try it out → Send a WhatsApp message, or configure a WhatsApp Sender and set the **Webhook URL** for “When a message comes in” to:
   ```
   https://YOUR_NGROK_OR_DOMAIN/webhooks/whatsapp
   ```
   Method: POST. Twilio sends form-encoded data; the backend replies with the next triage message and, when triage is done, a link to `APP_BASE_URL/chat?session_id=...` to complete booking on the web.

4. Send a WhatsApp message to your Twilio number; the bot will run GPT triage and then send the booking link.

### Test from the frontend

- Open **http://localhost:3000** and click the green **“Chat on WhatsApp”** button. It opens WhatsApp (app or web) with your clinic number so you can send the first message and run the triage there.
- For the bot to reply, the webhook must be reachable: run **ngrok http 8000**, set that URL in Twilio (step 3 above) and set `APP_BASE_URL` in `backend/.env` to your ngrok URL (or the URL where the app is reachable for the booking link).

## Demo credentials

- **Dentist dashboard**: username `dentist`, password `dentist123`

## Tested flow

1. Landing → **Start triage & book**
2. Answer triage questions (e.g. Tooth pain → 1–3 days → No swelling → No bleeding → type "not sure")
3. Fill patient form (name, phone, email) → **Continue to booking**
4. Pick date/time → **Confirm appointment**
5. Confirmation page
6. **Dentist login** → dashboard shows upcoming appointments
