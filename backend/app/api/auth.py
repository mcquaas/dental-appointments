from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from jose import jwt
import bcrypt
from app.config import settings

router = APIRouter()

# Precomputed bcrypt hash for "dentist123"
DEMO_PASSWORD_HASH = b"$2b$12$DF3keHAGbqiQcnpRoRHdouK9YUsheu5iUzObom1w/fXYV.7gyJtF6"


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


def create_token(sub: str) -> str:
    expire = datetime.utcnow() + timedelta(minutes=settings.jwt_expire_minutes)
    payload = {"sub": sub, "exp": expire}
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest):
    if body.username != "dentist" or not bcrypt.checkpw(body.password.encode(), DEMO_PASSWORD_HASH):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return TokenResponse(access_token=create_token(body.username))
