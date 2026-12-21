-- US1.1.2 : creation automatique du profil pour chaque nouveau compte
-- (inscription email/mot de passe OU premiere connexion avec Google).

-- 1. Nouvelles colonnes : photo et fournisseur de connexion
alter table public.profiles
  add column if not exists avatar_url text,
  add column if not exists provider text not null default 'email';

-- 2. Fonction appelee a chaque creation de compte dans auth.users
create or replace function public.handle_new_user()
returns trigger
language plpgsql
security definer
set search_path = ''
as $$
begin
  insert into public.profiles (id, full_name, email, avatar_url, provider)
  values (
    new.id,
    coalesce(
      nullif(new.raw_user_meta_data ->> 'full_name', ''),
      nullif(new.raw_user_meta_data ->> 'name', ''),
      split_part(new.email, '@', 1)
    ),
    new.email,
    coalesce(new.raw_user_meta_data ->> 'avatar_url', new.raw_user_meta_data ->> 'picture'),
    coalesce(new.raw_app_meta_data ->> 'provider', 'email')
  )
  on conflict do nothing;
  return new;
end;
$$;

-- 3. Declencheur (trigger) sur la creation des comptes
drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created
  after insert on auth.users
  for each row execute function public.handle_new_user();

-- 4. Creer les profils manquants pour les comptes deja existants
insert into public.profiles (id, full_name, email, avatar_url, provider)
select
  u.id,
  coalesce(
    nullif(u.raw_user_meta_data ->> 'full_name', ''),
    nullif(u.raw_user_meta_data ->> 'name', ''),
    split_part(u.email, '@', 1)
  ),
  u.email,
  coalesce(u.raw_user_meta_data ->> 'avatar_url', u.raw_user_meta_data ->> 'picture'),
  coalesce(u.raw_app_meta_data ->> 'provider', 'email')
from auth.users u
on conflict do nothing;

-- 5. Droits pour les utilisateurs connectes (les regles RLS de 001 s'appliquent)
grant select, insert, update on public.profiles to authenticated;
