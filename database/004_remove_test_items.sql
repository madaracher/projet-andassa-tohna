-- Supprime la table du premier test technique : le site ne l'utilise plus.
-- A executer seulement si cette table existe encore dans votre projet Supabase.
drop table if exists public.test_items;
