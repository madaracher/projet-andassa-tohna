# Tests — US1.1.2 Sign up or log in with Google OAuth

Task: T1.1.2.4 [Testing & QA]

## 1. Automated tests (backend)

File: `backend/tests/test_google_oauth.py` (6 tests, Supabase is mocked).

Run them:

```
docker compose build backend
docker compose run --rm backend pytest -q
```

| Case covered | Expected |
|---|---|
| `GET /api/auth/google` | 302 redirect to Supabase `/auth/v1/authorize?provider=google` with redirect to `/auth-callback.html` |
| `/me` with a profile in the database | Name / photo / provider from `profiles` (read with the user's own token, RLS) |
| `/me` without a profile yet | Falls back to Google name + photo |
| `/me` for an email account, database unavailable | Still answers with the account data |
| `/me` with expired token / without token | 401 |

## 2. Manual acceptance tests (`http://localhost:3000`)

| # | Steps | Expected result | Result |
|---|---|---|---|
| 1 | login.html → "Continue with Google" with an email that already has an account | Home page shows "Hello, <name>". In Supabase → Authentication → Users, the same user has the providers Email and Google, with no second account or profile | OK (22/12/2026) |
| 2 | login.html → "Continue with Google" with an account never used on the site | Home page shows "Hello, <Google name>". A new user with the provider Google is listed in Supabase | OK (22/12/2026), new user checked in Supabase |
| 3 | After test 2, Supabase → Table Editor → `profiles` | One new profile created automatically (name, email, photo, provider = google) | OK (22/12/2026) |
| 4 | Log out, then "Continue with Google" again with the same account | Logged in, no second profile created | OK (22/12/2026) |
| 5 | Refuse the access on the Google page | Back on the login page with "Google login cancelled…" | OK (22/12/2026), Google's refusal was simulated |
| 6 | Open `auth-callback.html` directly (no Google) | Back on the login page with "Google login failed. Please try again." | OK (22/12/2026) |
| 7 | Open login.html and register.html | The Google button is on both pages | OK (22/12/2026) |
| 8 | Click "LTR / RTL" on login.html | The Google button and the page switch between English and Hebrew | OK (22/12/2026) |
