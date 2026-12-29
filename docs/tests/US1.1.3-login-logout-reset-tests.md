# Tests — US1.1.3 Log in, log out, and reset forgotten password securely

Task: T1.1.3.4 [Testing & QA]

## 1. Automated tests (backend)

Files: `backend/tests/test_login_logout_reset.py` (18 tests) and `backend/tests/test_login_lockout.py` (7 tests). Supabase is mocked.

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
| 5 wrong passwords in a row | 6th try refused with 429 for 15 minutes, even with the right password |

## 2. Manual acceptance tests (`http://localhost:3000`)

"Automated" means that the browser tests in `tests/e2e/` cover this line, with a simulated Supabase.
Lines without a result must still be tested by hand with the real project: write the result, the date and the tester.

| # | Steps | Expected result | Result |
|---|---|---|---|
| 1 | login.html → correct email + password | Redirect to Home, "Hello, <name>" + "Log out" in the menu | Automated: OK (29/12/2026, simulated Supabase) |
| 2 | login.html → wrong password | Red "Wrong email or password.", password field emptied | Automated: OK (29/12/2026, simulated Supabase) |
| 3 | login.html → empty fields | Red "Email is required." / "Password is required." | Automated: OK (29/12/2026, simulated Supabase) |
| 4 | Logged in → click "Log out" | Back to Home, menu shows "Log in" / "Register" | Automated: OK (29/12/2026, simulated Supabase) |
| 5 | After log out, press the browser "Back" button | Still logged out | Automated: OK (29/12/2026, simulated Supabase) |
| 6 | Forgot password → valid email | Green "If an account exists…", email received | |
| 7 | Click the link in the email | reset-password.html opens with the form enabled | Automated: OK (29/12/2026, simulated Supabase) |
| 8 | New password `NewSecret456` twice | Green message, redirect to login, log in works with the new password | Automated: OK (29/12/2026, simulated Supabase) |
| 9 | Open the same reset link again | Red "invalid or has expired" | Automated: OK (29/12/2026, simulated Supabase) |
| 10 | Supabase → Table Editor → `auth_events` | Rows `login`, `logout`, `password_reset` for the user | |
| 11 | login.html → 5 wrong passwords, then the correct one | Red "Too many attempts…", login refused for 15 minutes | Automated: OK (29/12/2026, simulated Supabase) |
| 12 | Supabase → Authentication → email link expiration | 1800 seconds (30 minutes) | |
| 13 | Project started → `python scripts/measure_login.py` | Every login under 500 ms | |
