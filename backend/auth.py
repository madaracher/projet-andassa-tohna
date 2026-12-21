"""Authentication routes for Project andassa tohna.

The backend talks to Supabase Auth (GoTrue) through its REST API.
All Supabase calls go through the helpers `gotrue()` so they are easy to mock in tests.
"""
import os
import re

import httpx
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr, Field, field_validator

SUPABASE_URL = os.getenv("SUPABASE_URL", "").rstrip("/")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:3000").rstrip("/")

PASSWORD_RULE = (
    "Password must be at least 8 characters long and contain at least one letter and one number."
)

router = APIRouter(prefix="/api/auth", tags=["auth"])


# ---------------------------------------------------------------------------
# Supabase helpers
# ---------------------------------------------------------------------------
def gotrue(method, path, token=None, json=None, params=None):
    """Call the Supabase Auth REST API. Returns (status_code, data)."""
    headers = {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {token or SUPABASE_KEY}",
    }
    try:
        response = httpx.request(
            method,
            f"{SUPABASE_URL}/auth/v1{path}",
            headers=headers,
            json=json,
            params=params,
            timeout=10,
        )
    except httpx.HTTPError:
        raise HTTPException(status_code=503, detail="Authentication service is unavailable. Try again later.")
    try:
        data = response.json() if response.content else {}
    except ValueError:
        data = {}
    return response.status_code, data


def error_message(data):
    """Extract a readable error message from a Supabase Auth error response."""
    if not isinstance(data, dict):
        return ""
    return str(
        data.get("msg")
        or data.get("error_description")
        or data.get("message")
        or data.get("error")
        or ""
    )


def raise_for_service_error(status):
    """Map Supabase rate limits / server errors to clean API errors."""
    if status == 429:
        raise HTTPException(status_code=429, detail="Too many attempts. Please wait a few minutes and try again.")
    if status >= 500:
        raise HTTPException(status_code=502, detail="Authentication service error. Try again later.")


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------
def check_password(value: str) -> str:
    if len(value) < 8 or not re.search(r"[A-Za-z]", value) or not re.search(r"\d", value):
        raise ValueError(PASSWORD_RULE)
    return value


class RegisterRequest(BaseModel):
    full_name: str = Field(max_length=100)
    email: EmailStr
    password: str = Field(max_length=72)

    @field_validator("full_name")
    @classmethod
    def clean_full_name(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Full name must contain at least 2 characters.")
        return value

    @field_validator("password")
    @classmethod
    def password_rules(cls, value: str) -> str:
        return check_password(value)


# ---------------------------------------------------------------------------
# US1.1.1 - Register account with email and password
# ---------------------------------------------------------------------------
@router.post("/register", status_code=201)
def register(body: RegisterRequest):
    status, data = gotrue(
        "POST",
        "/signup",
        json={
            "email": body.email,
            "password": body.password,
            "data": {"full_name": body.full_name},
        },
        params={"redirect_to": f"{FRONTEND_URL}/login.html"},
    )

    message = error_message(data).lower()
    if status in (400, 422) and (
        "already" in message or (isinstance(data, dict) and data.get("error_code") == "user_already_exists")
    ):
        raise HTTPException(status_code=409, detail="An account with this email already exists.")
    raise_for_service_error(status)
    if status >= 400:
        raise HTTPException(status_code=400, detail=error_message(data) or "Registration failed.")

    user = data.get("user") or data
    # When email confirmation is enabled, Supabase hides existing accounts
    # by returning a user without identities.
    if user.get("identities") == []:
        raise HTTPException(status_code=409, detail="An account with this email already exists.")

    confirmation_required = not data.get("access_token")
    return {
        "status": "ok",
        "user_id": user.get("id"),
        "email": user.get("email"),
        "email_confirmation_required": confirmation_required,
        "message": (
            "Account created. Check your inbox to confirm your email address."
            if confirmation_required
            else "Account created. You can now log in."
        ),
    }
