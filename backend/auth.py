"""Authentication routes for Project andassa tohna.

The backend talks to Supabase Auth (GoTrue) through its REST API.
All Supabase calls go through the helpers `gotrue()` and `postgrest()`
so they are easy to mock in tests.
"""
import os
import re
from typing import Optional
from urllib.parse import urlencode

import httpx
from fastapi import APIRouter, BackgroundTasks, Header, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, EmailStr, Field, field_validator

from login_guard import login_guard

SUPABASE_URL = os.getenv("SUPABASE_URL", "").rstrip("/")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:3000").rstrip("/")

PASSWORD_RULE = (
    "Password must be at least 8 characters long and contain at least one uppercase letter and one number."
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


def postgrest(method, path, token, json=None, params=None):
    """Call the Supabase database REST API as the logged-in user. Returns (status_code, data)."""
    headers = {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Prefer": "return=minimal",
    }
    try:
        response = httpx.request(
            method,
            f"{SUPABASE_URL}/rest/v1{path}",
            headers=headers,
            json=json,
            params=params,
            timeout=10,
        )
    except httpx.HTTPError:
        return 503, None
    try:
        data = response.json() if response.content else None
    except ValueError:
        data = None
    return response.status_code, data


def log_event(token, user_id, event_type):
    """Record a security event in public.auth_events. Never blocks the user if it fails."""
    if not token or not user_id:
        return
    postgrest("POST", "/auth_events", token, json={"user_id": user_id, "event_type": event_type})


def public_user(user):
    """Only the user fields the frontend needs."""
    meta = user.get("user_metadata") or {}
    return {
        "id": user.get("id"),
        "email": user.get("email"),
        "full_name": meta.get("full_name") or meta.get("name") or "",
        "avatar_url": meta.get("avatar_url") or meta.get("picture"),
    }


def bearer_token(authorization: Optional[str]) -> str:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid Authorization header.")
    token = authorization.split(" ", 1)[1].strip()
    if not token:
        raise HTTPException(status_code=401, detail="Missing or invalid Authorization header.")
    return token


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
    if len(value) < 8 or not re.search(r"[A-Z]", value) or not re.search(r"\d", value):
        raise ValueError(PASSWORD_RULE)
    return value


class RegisterRequest(BaseModel):
    full_name: str = Field(max_length=100)
    email: EmailStr
    password: str = Field(max_length=72)
    accept_terms: bool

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

    @field_validator("accept_terms")
    @classmethod
    def terms_accepted(cls, value: bool) -> bool:
        if not value:
            raise ValueError("You must accept the Terms of Service and the Privacy Policy.")
        return value


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=72)


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    new_password: str = Field(max_length=72)

    @field_validator("new_password")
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


# ---------------------------------------------------------------------------
# US1.1.3 - Log in, log out, and reset forgotten password securely
# ---------------------------------------------------------------------------
@router.post("/login")
def login(body: LoginRequest, background: BackgroundTasks):
    # After 5 wrong passwords in a row, this email is blocked for 15 minutes.
    # Same rule for unknown emails, so it does not reveal which accounts exist.
    wait = login_guard.seconds_left(body.email)
    if wait:
        raise HTTPException(
            status_code=429,
            detail="Too many failed attempts. Please wait 15 minutes and try again.",
            headers={"Retry-After": str(wait)},
        )

    status, data = gotrue(
        "POST",
        "/token",
        json={"email": body.email, "password": body.password},
        params={"grant_type": "password"},
    )
    raise_for_service_error(status)
    if status >= 400:
        message = error_message(data).lower()
        if "not confirmed" in message or (isinstance(data, dict) and data.get("error_code") == "email_not_confirmed"):
            raise HTTPException(status_code=403, detail="Please confirm your email address before logging in.")
        login_guard.record_failure(body.email)
        # Same message for unknown email and wrong password (does not reveal which accounts exist)
        raise HTTPException(status_code=401, detail="Wrong email or password.")

    user = data.get("user") or {}
    login_guard.reset(body.email)
    # Saved after the answer is sent, so the user does not wait for it
    background.add_task(log_event, data.get("access_token"), user.get("id"), "login")
    return {
        "status": "ok",
        "access_token": data.get("access_token"),
        "refresh_token": data.get("refresh_token"),
        "expires_in": data.get("expires_in"),
        "expires_at": data.get("expires_at"),
        "user": public_user(user),
    }


@router.post("/logout")
def logout(authorization: Optional[str] = Header(default=None)):
    token = bearer_token(authorization)
    status, user = gotrue("GET", "/user", token=token)
    if status == 200:
        log_event(token, user.get("id"), "logout")
    # Revoke the session on Supabase (refresh tokens can no longer be used)
    gotrue("POST", "/logout", token=token)
    return {"status": "ok", "message": "You have been logged out."}


@router.post("/forgot-password")
def forgot_password(body: ForgotPasswordRequest):
    status, _ = gotrue(
        "POST",
        "/recover",
        json={"email": body.email},
        params={"redirect_to": f"{FRONTEND_URL}/reset-password.html"},
    )
    raise_for_service_error(status)
    # Always the same answer, so nobody can test which emails have an account
    return {
        "status": "ok",
        "message": "If an account exists for this email, a reset link has been sent. Check your inbox.",
    }


@router.post("/reset-password")
def reset_password(body: ResetPasswordRequest, authorization: Optional[str] = Header(default=None)):
    token = bearer_token(authorization)
    status, data = gotrue("PUT", "/user", token=token, json={"password": body.new_password})
    if status in (401, 403):
        raise HTTPException(status_code=401, detail="This reset link is invalid or has expired. Ask for a new one.")
    raise_for_service_error(status)
    if status >= 400:
        message = error_message(data)
        if isinstance(data, dict) and data.get("error_code") == "same_password":
            message = "The new password must be different from the old one."
        raise HTTPException(status_code=400, detail=message or "Could not change the password.")

    if data.get("email"):
        login_guard.reset(data["email"])
    log_event(token, data.get("id"), "password_reset")
    return {"status": "ok", "message": "Your password has been changed. You can now log in."}


# ---------------------------------------------------------------------------
# US1.1.2 - Sign up or log in with Google OAuth
# ---------------------------------------------------------------------------
@router.get("/google")
def google_login():
    """Send the browser to Google (through Supabase).

    After the user accepts, Supabase sends them back to /auth-callback.html with the
    session in the URL (#access_token=...). A new account and its profile are created
    automatically the first time (trigger from database/003_profiles_auto_create.sql).
    """
    query = urlencode({"provider": "google", "redirect_to": f"{FRONTEND_URL}/auth-callback.html"})
    return RedirectResponse(url=f"{SUPABASE_URL}/auth/v1/authorize?{query}", status_code=302)


@router.get("/me")
def me(authorization: Optional[str] = Header(default=None)):
    """Return the logged-in user and their profile (works for email and Google accounts)."""
    token = bearer_token(authorization)
    status, user = gotrue("GET", "/user", token=token)
    if status != 200 or not isinstance(user, dict) or not user.get("id"):
        raise HTTPException(status_code=401, detail="Your session has expired. Please log in again.")

    result = public_user(user)
    result["provider"] = (user.get("app_metadata") or {}).get("provider", "email")

    db_status, rows = postgrest(
        "GET", "/profiles", token, params={"id": f"eq.{user['id']}", "select": "*"}
    )
    if db_status == 200 and rows:
        profile = rows[0]
        result["full_name"] = profile.get("full_name") or result["full_name"]
        result["avatar_url"] = profile.get("avatar_url") or result["avatar_url"]
        result["provider"] = profile.get("provider") or result["provider"]

    return {"status": "ok", "user": result}
