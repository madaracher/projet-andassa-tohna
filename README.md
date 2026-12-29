# Andassa Tohna Project

Full-stack web application, containerized with **Docker Compose** and connected to a **Supabase** (PostgreSQL) cloud database.

## Architecture

- **Frontend (`frontend/`)**: HTML, CSS and JavaScript pages served by **Nginx** on `http://localhost:3000`, in English (LTR) and Hebrew (RTL).
- **Backend (`backend/`)**: **Python FastAPI** API on `http://localhost:8000` (interactive documentation on `/docs`). It checks the forms and talks to Supabase.
- **Database and accounts (Supabase)**:
  - `auth.users`: accounts and hashed passwords, managed by Supabase Auth
  - `public.profiles`: name, email, photo and login provider. A row is created automatically for each new account
  - `public.auth_events`: history of logins, logouts and password resets

Each user can only read and change their own rows (Row Level Security).

## Prerequisites

- **Docker Desktop** running
- **Git**
- A **Supabase** project
- For the Google login only: a **Google Cloud** project

## Setup and run

### 1. Create the `.env` file

At the project root:

```env
SUPABASE_URL=https://YOUR-PROJECT.supabase.co
SUPABASE_KEY=YOUR_SUPABASE_KEY
```

Both values are in the Supabase project settings (public `anon` key). Each member keeps their own `.env` file: it must never be pushed to GitHub.

`FRONTEND_URL` is optional. Add it only if the website is not on `http://localhost:3000`.

### 2. Create the tables

In the Supabase SQL editor, run these files from `database/` once, in this order:

1. `001_profiles.sql`
2. `002_auth_events.sql`
3. `003_profiles_auto_create.sql`

`004_remove_test_items.sql` is only for projects created before version 1.0.1. It deletes the old `test_items` table and its content.

### 3. Set up Supabase Auth

In the Supabase dashboard, under **Authentication**:

- **URL configuration**: set the site URL to `http://localhost:3000` and add `http://localhost:3000/**` to the redirect URLs.
- **Email provider**: turn on email confirmation, and set the email link expiration to `1800` seconds (30 minutes).

The email service included with Supabase is limited. To send emails to every user, set up an SMTP provider.

### 4. Set up the Google login (optional)

1. In Google Cloud, create an OAuth client of type "Web application".
2. Add this authorized redirect URI: `https://YOUR-PROJECT.supabase.co/auth/v1/callback`
3. In Supabase, turn on the Google provider and paste the client ID and secret there. Never put them in this repository.

### 5. Start the project

```bash
docker compose up --build
```

- Website: <http://localhost:3000>
- API documentation: <http://localhost:8000/docs>

To check that everything works, create an account, confirm the email, then log in: the home page shows your name.

To stop the project:

```bash
docker compose down
```

## Run the tests

These tests never call the real Supabase project.

Backend tests:

```bash
docker compose build backend
docker compose run --rm backend pytest -q
```

Browser tests (Playwright). Stop the project first, then:

```bash
docker compose build e2e
docker compose run --rm e2e
```

The manual tests of each user story are in `docs/tests/`. To measure the login time with the real project, start it and run `python scripts/measure_login.py`.

## Login protection

After 5 wrong passwords in a row, an email is blocked for 15 minutes. The counter is in the memory of the backend, so it restarts from zero with it.

## Git workflow and Agile organization

- No work without a task in Azure Boards.
- Each task has its own branch: `feature/<task number>-<short description>`.
- Each commit contains `AB#<task number>`.
- Code enters `main` only through a **Pull Request** that contains `Fixes AB#<task number>` and is approved by another member.

| Member | Role |
| --- | --- |
| Guershom | Scrum Master |
| Acher | Product Owner |
| Mattias | Backend developer |
| Ophir | Frontend developer |
