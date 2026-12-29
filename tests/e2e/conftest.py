"""Starts the website (frontend + backend + imitation of Supabase) and a browser."""
import functools
import os
import socket
import subprocess
import sys
import threading
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

import fake_supabase

ROOT = Path(__file__).resolve().parents[2]
SITE = "http://localhost:3000"
FAKE_PORT = 9999


class QuietFiles(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def wait_for_port(port):
    for _ in range(100):
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", port)) == 0:
                return
        time.sleep(0.1)
    raise RuntimeError(f"Nothing answers on port {port}")


def port_is_used(port):
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", port)) == 0


def start_backend():
    env = {
        **os.environ,
        "SUPABASE_URL": f"http://127.0.0.1:{FAKE_PORT}",
        "SUPABASE_KEY": "test-key",
        "FRONTEND_URL": SITE,
    }
    process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "main:app", "--port", "8000", "--log-level", "warning"],
        cwd=ROOT / "backend", env=env,
    )
    wait_for_port(8000)
    return process


@pytest.fixture(scope="session", autouse=True)
def website():
    for port in (3000, 8000, FAKE_PORT):
        if port_is_used(port):
            pytest.exit(f"Port {port} is already used. Stop the project first: docker compose down")
    fake = fake_supabase.start(FAKE_PORT)
    files = functools.partial(QuietFiles, directory=str(ROOT / "frontend"))
    front = ThreadingHTTPServer(("127.0.0.1", 3000), files)
    for server in (fake, front):
        threading.Thread(target=server.serve_forever, daemon=True).start()
    running = {"backend": start_backend()}
    yield running
    running["backend"].terminate()
    fake.shutdown()
    front.shutdown()


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        yield browser
        browser.close()


@pytest.fixture
def supabase():
    fake_supabase.state.reset()
    return fake_supabase.state


@pytest.fixture
def page(browser, supabase):
    context = browser.new_context(base_url=SITE)
    page = context.new_page()
    page.errors = []
    page.on("pageerror", lambda error: page.errors.append(str(error)))
    yield page
    context.close()
    assert page.errors == []
