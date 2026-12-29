"""Shared test setup.

Tests never call the real Supabase: the helper `auth.gotrue` is replaced by a fake
that records each call and returns the answer prepared by the test.
"""
import os
import sys
from types import SimpleNamespace

# Fake configuration (the real .env is never used in tests)
os.environ["SUPABASE_URL"] = "https://test-project.supabase.co"
os.environ["SUPABASE_KEY"] = "test.anon.key"
os.environ["FRONTEND_URL"] = "http://localhost:3000"

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

import auth  # noqa: E402
from login_guard import login_guard  # noqa: E402
from main import app  # noqa: E402


@pytest.fixture(autouse=True)
def empty_login_guard():
    login_guard.clear()
    yield
    login_guard.clear()


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def fake_supabase(monkeypatch):
    """Replace Supabase calls. Set answers with fake.answers[(METHOD, path)] = (status, data).

    Database calls (postgrest) are recorded in fake.db_calls, answers in fake.db_answers.
    """
    fake = SimpleNamespace(calls=[], answers={}, db_calls=[], db_answers={})

    def fake_gotrue(method, path, token=None, json=None, params=None):
        fake.calls.append(
            {"method": method, "path": path, "token": token, "json": json, "params": params}
        )
        return fake.answers.get((method, path), (200, {}))

    def fake_postgrest(method, path, token, json=None, params=None):
        fake.db_calls.append(
            {"method": method, "path": path, "token": token, "json": json, "params": params}
        )
        return fake.db_answers.get((method, path), (201, None))

    monkeypatch.setattr(auth, "gotrue", fake_gotrue)
    monkeypatch.setattr(auth, "postgrest", fake_postgrest)
    return fake
