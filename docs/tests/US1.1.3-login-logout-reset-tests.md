# Tests — US1.1.3 Log in, log out, and reset forgotten password securely

Task: T1.1.3.4 [Testing & QA]

## 1. Automated tests (backend)

File: `backend/tests/test_login_logout_reset.py` (18 tests, Supabase is mocked).

```
docker compose build backend
docker compose run --rm backend pytest -q
```

| Case covered | Expected |
|---|---|
| Correct email + password | 200, session (tokens) + user, `login` event saved |
| Wrong password / unknown email | 401 "Wrong email or password." (same message for both) |
| Email not confirmed | 403 |
| Empty password / invalid email | 422, Supabase not called |
| Too many attempts | 429 |
| Log out | session revoked on Supabase, `logout` event saved |
| Log out without token / with expired token | 401 / 200 |
| Forgot password | reset link with redirect to `/reset-password.html` |
| Forgot password, unknown email | same answer as a known email |
| Reset with valid link | password changed, `password_reset` event saved |
| Reset with expired link | 401 "invalid or has expired" |
| Weak password / same as old one | 422 / 400 |

## 2. Manual acceptance tests (`http://localhost:3000`)

Fill the "Result" column when you run them.

| # | Steps | Expected result | Result |
|---|---|---|---|
| 1 | login.html → correct email + password | Redirect to Home, "Hello, <name>" + "Log out" in the menu | |
| 2 | login.html → wrong password | Red "Wrong email or password.", password field emptied | |
| 3 | login.html → empty fields | Red "Email is required." / "Password is required." | |
| 4 | Logged in → click "Log out" | Back to Home, menu shows "Log in" / "Register" | |
| 5 | After log out, press the browser "Back" button | Still logged out | |
| 6 | Forgot password → valid email | Green "If an account exists…", email received | |
| 7 | Click the link in the email | reset-password.html opens with the form enabled | |
| 8 | New password `NewSecret456` twice | Green message, redirect to login, log in works with the new password | |
| 9 | Open the same reset link again | Red "invalid or has expired" | |
| 10 | Supabase → Table Editor → `auth_events` | Rows `login`, `logout`, `password_reset` for the user | |
