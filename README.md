# Projet Andassa Tohna

Application web full-stack conteneurisée avec **Docker Compose**, connectée à une base de données cloud **Supabase** (PostgreSQL).

## Architecture du système

- **Frontend (`frontend/`)** : interface web HTML/JS servie par **Nginx** sur `http://localhost:3000` (lecture `GET` et écriture `POST` via l'API backend).
- **Backend (`backend/`)** : API **Python FastAPI** (Uvicorn) exposée sur `http://localhost:8000` (documentation interactive sur `/docs`) et connectée à **Supabase**.
- **Base de données (Supabase Cloud)** : table `public.test_items` (colonne `content` de type `text`) avec les privilèges `SELECT` et `INSERT` accordés au rôle `anon`.

## Prérequis

- **Docker Desktop** actif
- **Git** configuré
- Projet **Supabase** configuré (`test_items` et droits SQL `SELECT` / `INSERT` pour `anon`)

## Configuration et lancement

1. Créer un fichier `.env` à la racine du projet (non suivi par Git via `.gitignore`) :

```env
SUPABASE_URL=[https://VOTRE-PROJET.supabase.co](https://VOTRE-PROJET.supabase.co)
SUPABASE_KEY=VOTRE_CLE_SUPABASE
