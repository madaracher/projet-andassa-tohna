"""US1.1.2 - Sign up or log in with Google OAuth (task T1.1.2.4)."""
from urllib.parse import parse_qs, urlparse

AUTH = {"Authorization": "Bearer google-jwt"}
GOOGLE_USER = {
    "id": "user-g",
    "email": "dana@gmail.com",
    "app_metadata": {"provider": "google"},
    "user_metadata": {"name": "Dana Google", "picture": "https://photo/google.png"},
}


# ---------------- Redirect to Google ----------------
def test_google_redirects_to_supabase_authorize(client):
    res = client.get("/api/auth/google", follow_redirects=False)
    assert res.status_code == 302
    url = urlparse(res.headers["location"])
    assert url.netloc == "test-project.supabase.co"
    assert url.path == "/auth/v1/authorize"
    query = parse_qs(url.query)
    assert query["provider"] == ["google"]
    assert query["redirect_to"] == ["http://localhost:3000/auth-callback.html"]


# ---------------- Current user (/me) ----------------
def test_me_returns_profile_from_database(client, fake_supabase):
    fake_supabase.answers[("GET", "/user")] = (200, GOOGLE_USER)
    fake_supabase.db_answers[("GET", "/profiles")] = (
        200,
        [{"id": "user-g", "full_name": "Dana L.", "avatar_url": "https://photo/db.png", "provider": "google"}],
    )
    res = client.get("/api/auth/me", headers=AUTH)
    assert res.status_code == 200
    user = res.json()["user"]
    assert user["full_name"] == "Dana L."  # the profile wins over Google's metadata
    assert user["avatar_url"] == "https://photo/db.png"
    assert user["provider"] == "google"
    db_call = fake_supabase.db_calls[0]
    assert db_call["params"]["id"] == "eq.user-g"
    assert db_call["token"] == "google-jwt"  # read with the user's own rights (RLS)


def test_me_falls_back_to_google_metadata_when_no_profile(client, fake_supabase):
    fake_supabase.answers[("GET", "/user")] = (200, GOOGLE_USER)
    fake_supabase.db_answers[("GET", "/profiles")] = (200, [])
    user = client.get("/api/auth/me", headers=AUTH).json()["user"]
    assert user["full_name"] == "Dana Google"
    assert user["avatar_url"] == "https://photo/google.png"
    assert user["provider"] == "google"


def test_me_email_account(client, fake_supabase):
    fake_supabase.answers[("GET", "/user")] = (
        200,
        {"id": "u1", "email": "a@b.com", "app_metadata": {"provider": "email"},
         "user_metadata": {"full_name": "Avi"}},
    )
    fake_supabase.db_answers[("GET", "/profiles")] = (503, None)  # database unavailable
    user = client.get("/api/auth/me", headers=AUTH).json()["user"]
    assert user["full_name"] == "Avi"
    assert user["provider"] == "email"


def test_me_expired_session(client, fake_supabase):
    fake_supabase.answers[("GET", "/user")] = (401, {"msg": "invalid JWT"})
    res = client.get("/api/auth/me", headers=AUTH)
    assert res.status_code == 401
    assert "expired" in res.json()["detail"]


def test_me_without_token(client, fake_supabase):
    res = client.get("/api/auth/me")
    assert res.status_code == 401
    assert fake_supabase.calls == []
