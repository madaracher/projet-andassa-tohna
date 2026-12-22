"""US1.1.1 - Register account with email and password (task T1.1.1.4)."""

VALID = {"full_name": "Dana Levi", "email": "dana@example.com", "password": "Secret123", "accept_terms": True}


def test_register_success_requires_email_confirmation(client, fake_supabase):
    fake_supabase.answers[("POST", "/signup")] = (
        200,
        {"id": "user-1", "email": "dana@example.com", "identities": [{"provider": "email"}]},
    )
    res = client.post("/api/auth/register", json=VALID)
    assert res.status_code == 201
    body = res.json()
    assert body["user_id"] == "user-1"
    assert body["email_confirmation_required"] is True
    assert "Check your inbox" in body["message"]


def test_register_success_without_confirmation(client, fake_supabase):
    fake_supabase.answers[("POST", "/signup")] = (
        200,
        {"access_token": "jwt", "user": {"id": "user-2", "email": "dana@example.com", "identities": [{}]}},
    )
    res = client.post("/api/auth/register", json=VALID)
    assert res.status_code == 201
    assert res.json()["email_confirmation_required"] is False


def test_register_sends_name_and_redirect_to_supabase(client, fake_supabase):
    fake_supabase.answers[("POST", "/signup")] = (200, {"id": "u", "identities": [{}]})
    client.post("/api/auth/register", json={**VALID, "full_name": "  Dana Levi  "})
    call = fake_supabase.calls[0]
    assert call["json"]["email"] == "dana@example.com"
    assert call["json"]["data"]["full_name"] == "Dana Levi"  # spaces removed
    assert call["params"]["redirect_to"] == "http://localhost:3000/login.html"


def test_register_existing_email_hidden_by_supabase(client, fake_supabase):
    # With email confirmation on, Supabase returns a user without identities
    fake_supabase.answers[("POST", "/signup")] = (200, {"id": "x", "identities": []})
    res = client.post("/api/auth/register", json=VALID)
    assert res.status_code == 409
    assert "already exists" in res.json()["detail"]


def test_register_existing_email_error(client, fake_supabase):
    fake_supabase.answers[("POST", "/signup")] = (
        422,
        {"error_code": "user_already_exists", "msg": "User already registered"},
    )
    res = client.post("/api/auth/register", json=VALID)
    assert res.status_code == 409


def test_register_invalid_email(client, fake_supabase):
    res = client.post("/api/auth/register", json={**VALID, "email": "not-an-email"})
    assert res.status_code == 422
    assert fake_supabase.calls == []  # Supabase is never called


def test_register_password_too_short(client, fake_supabase):
    res = client.post("/api/auth/register", json={**VALID, "password": "abc1"})
    assert res.status_code == 422
    assert "at least 8 characters" in res.text
    assert fake_supabase.calls == []


def test_register_password_without_number(client, fake_supabase):
    res = client.post("/api/auth/register", json={**VALID, "password": "Abcdefghij"})
    assert res.status_code == 422


def test_register_password_without_letter(client, fake_supabase):
    res = client.post("/api/auth/register", json={**VALID, "password": "1234567890"})
    assert res.status_code == 422


def test_register_password_without_uppercase(client, fake_supabase):
    res = client.post("/api/auth/register", json={**VALID, "password": "secret123"})
    assert res.status_code == 422
    assert "uppercase" in res.text
    assert fake_supabase.calls == []


def test_register_terms_refused(client, fake_supabase):
    res = client.post("/api/auth/register", json={**VALID, "accept_terms": False})
    assert res.status_code == 422
    assert "Terms of Service" in res.text
    assert fake_supabase.calls == []


def test_register_terms_missing(client, fake_supabase):
    body = {key: value for key, value in VALID.items() if key != "accept_terms"}
    res = client.post("/api/auth/register", json=body)
    assert res.status_code == 422
    assert fake_supabase.calls == []


def test_register_name_too_short(client, fake_supabase):
    res = client.post("/api/auth/register", json={**VALID, "full_name": " a "})
    assert res.status_code == 422


def test_register_missing_field(client, fake_supabase):
    res = client.post("/api/auth/register", json={"email": "dana@example.com"})
    assert res.status_code == 422


def test_register_rate_limited(client, fake_supabase):
    fake_supabase.answers[("POST", "/signup")] = (429, {"msg": "rate limit"})
    res = client.post("/api/auth/register", json=VALID)
    assert res.status_code == 429


def test_register_supabase_down(client, fake_supabase):
    fake_supabase.answers[("POST", "/signup")] = (500, {})
    res = client.post("/api/auth/register", json=VALID)
    assert res.status_code == 502
