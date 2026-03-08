from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database (set USE_SQLITE=1 to run without Docker)
    use_sqlite: bool = False  # Set USE_SQLITE=true to run without Docker
    database_url: str = "postgresql+asyncpg://dental:dental@localhost:5432/dental_app"
    database_url_sync: str = "postgresql://dental:dental@localhost:5432/dental_app"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # Auth
    jwt_secret: str = "dev-secret-change-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60 * 24 * 7  # 7 days

    # App
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"

    # OpenAI (optional; if set, triage uses GPT)
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    # Twilio WhatsApp
    twilio_account_sid: str = ""
    twilio_auth_token: str = ""
    twilio_whatsapp_number: str = ""  # e.g. whatsapp:+17199744155 or +17199744155
    app_base_url: str = "http://localhost:3000"  # For WhatsApp booking link

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
