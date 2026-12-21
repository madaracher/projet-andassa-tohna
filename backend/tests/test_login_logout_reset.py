"""US1.1.3 - Log in, log out, and reset forgotten password securely (task T1.1.3.4)."""

USER = {
    "id": "user-1",
    "email": "dana@example.com",
    "user_metadata": {"full_name": "Dana Levi"},
}
SESSION = {
    "access_token": "access-jwt",
    "refresh_token": "refresh-token",
    "expires_in": 3600,
    "expires_at": 1999999999,
    "user": USER,
}
AUTH = {"Authorization": "Bearer access-jwt"}


# ---------------- Log in ----------------
def test_login_success_returns_session_and_user(client, fake_supabase):
    fake_supabase.answers[("POST", "/token")] = (200, SESSION)
    res = client.post("/api/auth/login", json={"email": "dana@example.com", "password": "Secret123"})
    assert res.status_code == 200
    body = res.json()
    assert body["access_token"] == "access-jwt"
    assert body["refresh_token"] == "refresh-token"
    assert body["user"] == {
        "id": "user-1",
        "email": "dana@example.com",
        "full_name": "Dana Levi",
        "avatar_url": None,
    }
    assert fake_supabase.calls[0]["params"] == {"grant_type": "password"}


def test_login_records_login_event(client, fake_supabase):
    fake_supabase.answers[("POST", "/token")] = (200, SESSION)
    client.post("/api/auth/login", json={"email": "dana@example.com", "password": "Secret123"})
    event = fake_supabase.db_calls[0]
    assert event["path"] == "/auth_events"
    assert event["token"] == "access-jwt"
    assert event["json"] == {"user_id": "user-1", "event_type": "login"}


def test_login_wrong_password(client, fake_supabase):
    fake_supabase.answers[("POST", "/token")] = (
        400,
        {"error_code": "invalid_credentials", "msg": "Invalid login credentials"},
    )
    res = client.post("/api/auth/login", json={"email": "dana@example.com", "password": "Wrong123"})
    assert res.status_code == 401
    assert res.json()["detail"] == "Wrong email or password."
    assert fake_supabase.db_calls == []  # no event for a failed login


def test_login_email_not_confirmed(client, fake_supabase):
    fake_supabase.answers[("POST", "/token")] = (
        400,
        {"error_code": "email_not_confirmed", "msg": "Email not confirmed"},
    )
    res = client.post("/api/auth/login", json={"email": "dana@example.com", "password": "Secret123"})
    assert res.status_code == 403
    assert "confirm your email" in res.json()["detail"]


def test_login_empty_password(client, fake_supabase):
    res = client.post("/api/auth/login", json={"email": "dana@example.com", "password": ""})
    assert res.status_code == 422
    assert fake_supabase.calls == []


def test_login_invalid_email(client, fake_supabase):
    res = client.post("/api/auth/login", json={"email": "dana", "password": "Secret123"})
    assert res.status_code == 422


def test_login_rate_limited(client, fake_supabase):
    fake_supabase.answers[("POST", "/token")] = (429, {})
    res = client.post("/api/auth/login", json={"email": "dana@example.com", "password": "Secret123"})
    assert res.status_code == 429


# ---------------- Log out ----------------
def test_logout_revokes_session_and_records_event(client, fake_supabase):
    fake_supabase.answers[("GET", "/user")] = (200, USER)
    fake_supabase.answers[("POST", "/logout")] = (204, {})
    res = client.post("/api/auth/logout", headers=AUTH)
    assert res.status_code == 200
    paths = [(c["method"], c["path"], c["token"]) for c in fake_supabase.calls]
    assert ("POST", "/logout", "access-jwt") in paths
    assert fake_supabase.db_calls[0]["json"] == {"user_id": "user-1", "event_type": "logout"}


def test_logout_without_token(client, fake_supabase):
    res = client.post("/api/auth/logout")
    assert res.status_code == 401


def test_logout_with_expired_token_still_ok(client, fake_supabase):
    fake_supabase.answers[("GET", "/user")] = (401, {"msg": "invalid JWT"})
    res = client.post("/api/auth/logout", headers=AUTH)
    assert res.status_code == 200
    assert fake_supabase.db_calls == []


# ---------------- Forgot password ----------------
def test_forgot_password_sends_link_with_redirect(client, fake_supabase):
    fake_supabase.answers[("POST", "/recover")] = (200, {})
    res = client.post("/api/auth/forgot-password", json={"email": "dana@example.com"})
    assert res.status_code == 200
    call = fake_supabase.calls[0]
    assert call["json"] == {"email": "dana@example.com"}
    assert call["params"]["redirect_to"] == "http://localhost:3000/reset-password.html"


def test_forgot_password_same_answer_for_unknown_email(client, fake_supabase):
    fake_supabase.answers[("POST", "/recover")] = (200, {})
    known = client.post("/api/auth/forgot-password", json={"email": "dana@example.com"}).json()
    unknown = client.post("/api/auth/forgot-password", json={"email": "nobody@example.com"}).json()
    assert known == unknown


def test_forgot_password_invalid_email(client, fake_supabase):
    res = client.post("/api/auth/forgot-password", json={"email": "abc"})
    assert res.status_code == 422
    assert fake_supabase.calls == []


# ---------------- Reset password ----------------
def test_reset_password_success(client, fake_supabase):
    fake_supabase.answers[("PUT", "/user")] = (200, USER)
    res = client.post("/api/auth/reset-password", json={"new_password": "NewSecret456"}, headers=AUTH)
    assert res.status_code == 200
    call = fake_supabase.calls[0]
    assert call["json"] == {"password": "NewSecret456"}
    assert call["token"] == "access-jwt"
    assert fake_supabase.db_calls[0]["json"]["event_type"] == "password_reset"


def test_reset_password_expired_link(client, fake_supabase):
    fake_supabase.answers[("PUT", "/user")] = (401, {"msg": "invalid JWT"})
    res = client.post("/api/auth/reset-password", json={"new_password": "NewSecret456"}, headers=AUTH)
    assert res.status_code == 401
    assert "expired" in res.json()["detail"]


def test_reset_password_weak_password(client, fake_supabase):
    res = client.post("/api/auth/reset-password", json={"new_password": "short"}, headers=AUTH)
    assert res.status_code == 422
    assert fake_supabase.calls == []


def test_reset_password_same_as_old(client, fake_supabase):
    fake_supabase.answers[("PUT", "/user")] = (422, {"error_code": "same_password", "msg": "..."})
    res = client.post("/api/auth/reset-password", json={"new_password": "Secret123"}, headers=AUTH)
    assert res.status_code == 400
    assert "different" in res.json()["detail"]


def test_reset_password_without_token(client, fake_supabase):
    res = client.post("/api/auth/reset-password", json={"new_password": "NewSecret456"})
    assert res.status_code == 401
