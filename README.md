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
