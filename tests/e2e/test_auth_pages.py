"""Browser tests of the Sprint1 pages (register, log in, log out, reset, Google).

Each test names the line it covers in docs/tests/ (for example US1.1.3 #2).
"""
import re

from playwright.sync_api import expect

EMAIL = "dana@example.com"
PASSWORD = "Secret123"


def message(page):
    return page.locator("#message")


def fill_register(page, name="Dana Levi", email=EMAIL, password=PASSWORD, confirm=None, terms=True):
    page.goto("/register.html")
    page.fill("#fullName", name)
    page.fill("#email", email)
    page.fill("#password", password)
    page.fill("#confirmPassword", password if confirm is None else confirm)
    if terms:
        page.check("#acceptTerms")
    page.click("#submitButton")


def log_in(page, email=EMAIL, password=PASSWORD):
    page.goto("/login.html")
    page.fill("#email", email)
    page.fill("#password", password)
    page.click("#submitButton")


# ---------- US1.1.1 Register ----------
def test_register_confirm_email_then_log_in(page, supabase):  # US1.1.1 #1, #2
    fill_register(page)
    expect(message(page)).to_contain_text("Check your inbox")
    page.wait_for_url("**/login.html")
    log_in(page)
    expect(message(page)).to_contain_text("confirm your email")
    supabase.confirmed.add(EMAIL)
    page.goto("/index.html")
    page.goto(supabase.links[EMAIL])
    expect(message(page)).to_contain_text("Your email is confirmed")
    log_in(page)
    expect(page.locator(".hello")).to_have_text("Hello, Dana Levi")


def test_register_with_an_existing_email(page, supabase):  # US1.1.1 #3
    supabase.add_user(EMAIL, PASSWORD, "Dana Levi")
    fill_register(page)
    expect(message(page)).to_contain_text("already exists")


def test_register_form_errors(page):  # US1.1.1 #4, #5, #6, #6a, #6b
    fill_register(page, email="abc")
    expect(message(page)).to_contain_text("valid email")
    for weak in ("abc", "secret123"):
        fill_register(page, password=weak)
        expect(message(page)).to_contain_text("at least one uppercase letter")
    fill_register(page, confirm="Other1234")
    expect(message(page)).to_contain_text("do not match")
    fill_register(page, terms=False)
    expect(message(page)).to_contain_text("must accept")


def test_register_when_the_server_is_stopped(page, website):  # US1.1.1 #7
    from conftest import start_backend

    website["backend"].terminate()
    website["backend"].wait()
    try:
        fill_register(page)
        expect(message(page)).to_contain_text("Cannot reach the server")
    finally:
        website["backend"] = start_backend()


def test_pages_in_hebrew(page):  # US1.1.1 #9
    titles = {
        "index.html": "שוק אונליין",
        "register.html": "יצירת חשבון",
        "login.html": "התחברות",
        "forgot-password.html": "שכחת סיסמה?",
        "reset-password.html": "בחירת סיסמה חדשה",
    }
    page.goto("/index.html")
    page.click(".dir-toggle")
    for path, title in titles.items():
        page.goto("/" + path)
        expect(page.locator("html")).to_have_attribute("dir", "rtl")
        expect(page.locator("h1")).to_have_text(title)


def test_pages_fit_a_phone(page):  # US1.1.1 #10
    page.set_viewport_size({"width": 360, "height": 740})
    for path in ("index", "register", "login", "forgot-password", "reset-password"):
        page.goto(f"/{path}.html")
        assert page.evaluate("document.documentElement.scrollWidth") <= 360, path


# ---------- US1.1.3 Log in, log out, reset ----------
def test_log_in_and_log_out(page, supabase):  # US1.1.3 #1, #4, #5, #10
    supabase.add_user(EMAIL, PASSWORD, "Dana Levi")
    log_in(page)
    expect(page.locator(".hello")).to_have_text("Hello, Dana Levi")
    expect(page.locator("#userEmail")).to_have_text(EMAIL)
    page.click("#logoutButton")
    expect(page.locator("#nav")).to_contain_text("Log in")
    page.go_back()
    expect(page.locator("#nav")).to_contain_text("Log in")
    expect(page.locator(".hello")).to_have_count(0)
    assert supabase.events == ["login", "logout"]


def test_log_in_errors(page, supabase):  # US1.1.3 #2, #3
    supabase.add_user("errors@example.com", PASSWORD, "Dana Levi")
    log_in(page, email="errors@example.com", password="Wrong123")
    expect(message(page)).to_have_text("Wrong email or password.")
    expect(page.locator("#password")).to_have_value("")
    log_in(page, email="", password="")
    expect(message(page)).to_contain_text("Email is required.")
    expect(message(page)).to_contain_text("Password is required.")


def test_log_in_is_blocked_after_5_wrong_passwords(page, supabase):  # US1.1.3 acceptance criterion
    supabase.add_user("blocked@example.com", PASSWORD, "Dana Levi")
    for _ in range(5):
        log_in(page, email="blocked@example.com", password="Wrong123")
        expect(message(page)).to_have_text("Wrong email or password.")
    log_in(page, email="blocked@example.com")
    expect(message(page)).to_contain_text("Too many attempts")


def test_reset_a_forgotten_password(page, supabase):  # US1.1.3 #6, #7, #8, #9
    supabase.add_user(EMAIL, PASSWORD, "Dana Levi")
    page.goto("/forgot-password.html")
    page.fill("#email", EMAIL)
    page.click("#submitButton")
    expect(message(page)).to_contain_text("If an account exists")

    link = supabase.links[EMAIL]
    page.goto(link)
    page.fill("#password", "NewSecret456")
    page.fill("#confirmPassword", "NewSecret456")
    page.click("#submitButton")
    expect(message(page)).to_contain_text("has been changed")
    page.wait_for_url("**/login.html")
    log_in(page, password="NewSecret456")
    expect(page.locator(".hello")).to_have_text("Hello, Dana Levi")

    # The same link cannot be used twice
    page.goto(link)
    page.fill("#password", "Another789")
    page.fill("#confirmPassword", "Another789")
    page.click("#submitButton")
    expect(message(page)).to_contain_text("invalid or has expired")


# ---------- US1.1.2 Google ----------
def test_google_login(page, supabase):
    page.goto("/login.html")
    page.click(".btn-google")
    expect(page.locator(".hello")).to_have_text("Hello, Google User")
    expect(page).to_have_url(re.compile("index.html$"))


def test_google_login_refused(page, supabase):
    supabase.google_refused = True
    page.goto("/login.html")
    page.click(".btn-google")
    expect(message(page)).to_contain_text("Google login cancelled")
