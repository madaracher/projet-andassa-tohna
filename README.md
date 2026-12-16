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
SUPABASE_URL=[https://VOTRE-PROJET.supabase.co](https://VOTRE-PROJET.supabase.co)
SUPABASE_KEY=VOTRE_CLE_SUPABASE# projet-andassa-tohna

## Workflow Git et organisation Agile

- **Branches et Pull Requests** : la branche principale (`main`) est protégée ; chaque membre travaille sur une branche dédiée (`feat/...`, `docs/...`) et soumet une **Pull Request** revue par l'équipe avant fusion.
- **Équipe, rôles et répartition des tâches** :
  - **Guershom (Scrum Master & Backend — Lecture `GET`)** : coordination des sprints/points d'avancement, suivi des PR et gestion de la route `GET /api/items` (lecture des éléments depuis Supabase et gestion des erreurs).
  - **Acher (Product Owner & Architecture / Intégration End-to-End)** : cadrage des besoins et du périmètre fonctionnel, orchestration Docker Compose (`backend` + `frontend`), liaison Supabase (`test_items`, privilèges `anon`) et documentation du `README.md`.
  - **Mattias (Développeur Backend — Écriture `POST` & Validation API)** : implémentation et validation de la route `POST /api/items` (validation Pydantic, insertion dans Supabase) et tests des endpoints sur `/docs`.
  - **Ophir (Développeur Frontend & UX/UI)** : développement de l'interface HTML/JS servie par Nginx (`http://localhost:3000`), connexion aux appels `GET` et `POST` et affichage des retours/états utilisateur.
