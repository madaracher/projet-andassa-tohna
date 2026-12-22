# Andassa Tohna Project

Full-stack web application, containerized with **Docker Compose** and connected to a **Supabase** (PostgreSQL) cloud database.

## Architecture

- **Frontend (`frontend/`)**: HTML/JS web page served by **Nginx** on `http://localhost:3000` (sends data with `POST` and displays it with `GET`).
- **Backend (`backend/`)**: **Python FastAPI** API (Uvicorn) available on `http://localhost:8000` (interactive documentation on `/docs`) and connected to **Supabase**.
- **Database (Supabase)**: `public.test_items` table (`content` column of type `text`) with `SELECT` and `INSERT` privileges granted to the `anon` role.

## Prerequisites

- **Docker Desktop** running
- **Git** configured
- A **Supabase** project with the `test_items` table and the `SELECT` / `INSERT` SQL privileges for `anon`

## Setup and run

1. Create a `.env` file at the project root (excluded from Git by `.gitignore`):

```env
SUPABASE_URL=https://YOUR-PROJECT.supabase.co
SUPABASE_KEY=YOUR_SUPABASE_KEY
```

Both values are in the Supabase project settings (public `anon` key). Each member keeps their own `.env` file: it must never be pushed to GitHub.

2. In the Supabase SQL editor, run the scripts from the `database/` folder once, in this order:

   - `001_profiles.sql`
   - `002_auth_events.sql`
   - `003_profiles_auto_create.sql`

3. Build and start the containers from the project root:

```bash
docker compose up --build
```

4. Open the application:

   - Frontend: <http://localhost:3000>
   - API documentation: <http://localhost:8000/docs>

5. Check that everything works: on the home page, send a message, then click "Charger les données" (Load data). The message should appear in the list.

To stop the application:

```bash
docker compose down
```

## Run the tests

The backend tests never call the real Supabase project:

```bash
docker compose build backend
docker compose run --rm backend pytest -q
```

The manual tests for each user story are described in `docs/tests/`.

## Git workflow and Agile organization

- **Branches and Pull Requests**: the main branch (`main`) is protected; each member works on a dedicated branch (`feat/...`, `docs/...`) and submits a **Pull Request** reviewed by the team before merging.
- **Team, roles and task distribution**:
  - **Guershom (Scrum Master & Backend — `GET` / Read)**: coordinates sprints and progress meetings, follows up on PRs, and owns the `GET /api/items` route (reading items from Supabase and error handling).
  - **Acher (Product Owner & Architecture / End-to-End Integration)**: defines the requirements and functional scope, Docker Compose orchestration (`backend` + `frontend`), Supabase connection (`test_items`, `anon` privileges) and the `README.md` documentation.
  - **Mattias (Backend Developer — `POST` / Write & API Validation)**: implements and validates the `POST /api/items` route (Pydantic validation, insertion into Supabase) and tests the endpoints on `/docs`.
  - **Ophir (Frontend Developer & UX/UI)**: develops the HTML/JS interface served by Nginx (`http://localhost:3000`), connects it to the `GET` and `POST` calls, and displays feedback and states to the user.
