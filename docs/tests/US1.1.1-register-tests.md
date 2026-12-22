# Tests — US1.1.1 Register account with email and password

Task: T1.1.1.4 [Testing & QA]

## 1. Automated tests (backend)

File: `backend/tests/test_register.py` (16 tests, Supabase is mocked).

Run them:

```
docker compose build backend
docker compose run --rm backend pytest -q
```

| Case covered | Expected |
|---|---|
| Valid registration (email confirmation on) | 201 + "Check your inbox" |
| Valid registration (email confirmation off) | 201 |
| Name + redirect URL sent to Supabase | full_name trimmed, redirect to `/login.html` |
| Email already used (hidden by Supabase / explicit error) | 409 |
| Invalid email, missing field | 422, Supabase not called |
| Password < 8 chars / no number / no letter / no uppercase letter | 422 |
| Terms of Service not accepted or missing | 422, Supabase not called |
| Name < 2 chars | 422 |
| Rate limit / Supabase error | 429 / 502 |

## 2. Manual acceptance tests (frontend `http://localhost:3000/register.html`)

Fill the "Result" column when you run them.

| # | Steps | Expected result | Result |
|---|---|---|---|
| 1 | Fill name, valid email, `Secret123` twice, tick the terms box → Create account | Green message "Account created…", redirect to login page | |
| 2 | Confirmation email received → click the link | Redirected to the site, account confirmed | |
| 3 | Register again with the same email | Red message "An account with this email already exists" | |
| 4 | Email `abc` | Red message "Please enter a valid email address." | |
| 5 | Password `abc` | Red message with the password rules | |
| 6 | Two different passwords | Red message "The two passwords do not match." | |
| 6a | Password `secret123` (no uppercase letter) | Red message with the password rules | |
| 6b | Leave the terms box unticked | Red message "You must accept the Terms of Service…" | |
| 7 | Stop the backend (`docker compose stop backend`) and submit | Red message "Cannot reach the server…" | |
| 8 | Supabase → Authentication → Users | The new user is listed | |
| 9 | Click "LTR / RTL" | The form switches between English (LTR) and Hebrew (RTL) and stays readable | |
| 10 | Open the page on a phone width (F12 → device toolbar) | Form fits the screen | |
