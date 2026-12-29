"""US1.1.3 - Login is blocked after 5 wrong passwords in a row."""
from login_guard import LoginGuard

WRONG = (400, {"error_code": "invalid_credentials", "msg": "Invalid login credentials"})
OK = (200, {"access_token": "jwt", "user": {"id": "user-1", "email": "dana@example.com"}})


def attempt(client, email="dana@example.com", password="Wrong123"):
    return client.post("/api/auth/login", json={"email": email, "password": password})


def test_sixth_attempt_is_blocked_even_with_the_right_password(client, fake_supabase):
    fake_supabase.answers[("POST", "/token")] = WRONG
    assert [attempt(client).status_code for _ in range(5)] == [401] * 5

    fake_supabase.answers[("POST", "/token")] = OK
    res = attempt(client, password="Secret123")
    assert res.status_code == 429
    assert "Too many failed attempts" in res.json()["detail"]
    assert 0 < int(res.headers["retry-after"]) <= 900
    assert len(fake_supabase.calls) == 5  # Supabase is not called while blocked


def test_success_resets_the_counter(client, fake_supabase):
    fake_supabase.answers[("POST", "/token")] = WRONG
    for _ in range(4):
        attempt(client)
    fake_supabase.answers[("POST", "/token")] = OK
    assert attempt(client).status_code == 200
    fake_supabase.answers[("POST", "/token")] = WRONG
    assert [attempt(client).status_code for _ in range(5)] == [401] * 5


def test_other_accounts_are_not_blocked(client, fake_supabase):
    fake_supabase.answers[("POST", "/token")] = WRONG
    for _ in range(5):
        attempt(client)
    assert attempt(client, email="noa@example.com").status_code == 401


def test_letter_case_of_the_email_does_not_avoid_the_block(client, fake_supabase):
    fake_supabase.answers[("POST", "/token")] = WRONG
    for _ in range(5):
        attempt(client)
    assert attempt(client, email="DANA@example.com").status_code == 429


def test_service_errors_are_not_counted(client, fake_supabase):
    fake_supabase.answers[("POST", "/token")] = (500, {})
    for _ in range(6):
        assert attempt(client).status_code == 502


def test_password_reset_removes_the_block(client, fake_supabase):
    fake_supabase.answers[("POST", "/token")] = WRONG
    for _ in range(5):
        attempt(client)
    fake_supabase.answers[("PUT", "/user")] = (200, {"id": "user-1", "email": "dana@example.com"})
    client.post(
        "/api/auth/reset-password",
        json={"new_password": "NewSecret456"},
        headers={"Authorization": "Bearer jwt"},
    )
    fake_supabase.answers[("POST", "/token")] = OK
    assert attempt(client).status_code == 200


def test_block_ends_after_15_minutes():
    now = [1000.0]
    guard = LoginGuard(clock=lambda: now[0])
    for _ in range(5):
        guard.record_failure("dana@example.com")
    now[0] += 14 * 60
    assert guard.seconds_left("dana@example.com") == 60
    now[0] += 60
    assert guard.seconds_left("dana@example.com") == 0
