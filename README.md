# Projet Andassa Tohna

Application web full-stack conteneurisée avec **Docker Compose** et reliée à une base de données cloud **Supabase** (PostgreSQL).

## Architecture

- **Frontend (`frontend/`)** : page web HTML/JS servie par **Nginx** sur `http://localhost:3000` (envoi `POST` et affichage `GET`).
- **Backend (`backend/`)** : API **Python FastAPI** (Uvicorn) exposée sur `http://localhost:8000` (documentation interactive sur `/docs`) et connectée à **Supabase**.
- **Base de données (Supabase)** : table `public.test_items` (colonne `content` en `text`) avec les droits `SELECT` et `INSERT` accordés au rôle `anon`.

## Prérequis

- **Docker Desktop** démarré
- **Git** configuré
- Un projet **Supabase** avec la table `test_items` et les droits SQL `SELECT` / `INSERT` pour `anon`

## Installation et lancement

1. Créer un fichier `.env` à la racine du projet (exclu de Git via `.gitignore`) :

```env
SUPABASE_URL=https://VOTRE-PROJET.supabase.co
SUPABASE_KEY=VOTRE_CLE_SUPABASE
```

Les deux valeurs se trouvent dans les paramètres du projet Supabase (clé publique `anon`). Chaque membre garde son propre fichier `.env` : il ne doit jamais être envoyé sur GitHub.

2. Dans l'éditeur SQL de Supabase, exécuter une fois les scripts du dossier `database/`, dans l'ordre :

   - `001_profiles.sql`
   - `002_auth_events.sql`
   - `003_profiles_auto_create.sql`

3. Construire et lancer les conteneurs depuis la racine du projet :

```bash
docker compose up --build
```

4. Ouvrir l'application :

   - Frontend : <http://localhost:3000>
   - Documentation de l'API : <http://localhost:8000/docs>

5. Vérifier que tout fonctionne : sur la page d'accueil, envoyer un message puis cliquer sur « Charger les données ». Le message doit apparaître dans la liste.

Pour arrêter l'application :

```bash
docker compose down
```

## Lancer les tests

Les tests du backend n'appellent jamais le vrai projet Supabase :

```bash
docker compose build backend
docker compose run --rm backend pytest -q
```

Les tests manuels de chaque user story sont décrits dans `docs/tests/`.

## Workflow Git et organisation Agile

- **Branches et Pull Requests** : la branche principale (`main`) est protégée ; chaque membre travaille sur une branche dédiée (`feat/...`, `docs/...`) et soumet une **Pull Request** revue par l'équipe avant fusion.
- **Équipe, rôles et répartition des tâches** :
  - **Guershom (Scrum Master & Backend — Lecture `GET`)** : coordination des sprints/points d'avancement, suivi des PR et gestion de la route `GET /api/items` (lecture des éléments depuis Supabase et gestion des erreurs).
  - **Acher (Product Owner & Architecture / Intégration End-to-End)** : cadrage des besoins et du périmètre fonctionnel, orchestration Docker Compose (`backend` + `frontend`), liaison Supabase (`test_items`, privilèges `anon`) et documentation du `README.md`.
  - **Mattias (Développeur Backend — Écriture `POST` & Validation API)** : implémentation et validation de la route `POST /api/items` (validation Pydantic, insertion dans Supabase) et tests des endpoints sur `/docs`.
  - **Ophir (Développeur Frontend & UX/UI)** : développement de l'interface HTML/JS servie par Nginx (`http://localhost:3000`), connexion aux appels `GET` et `POST` et affichage des retours/états utilisateur.
