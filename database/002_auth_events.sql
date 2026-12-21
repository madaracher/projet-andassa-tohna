-- US1.1.3 : historique de securite des connexions (login / logout / reset password)
-- Chaque utilisateur ne peut lire et ajouter que ses propres evenements (RLS).
create table if not exists public.auth_events (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  event_type text not null check (event_type in ('login', 'logout', 'password_reset')),
  created_at timestamptz not null default now()
);

create index if not exists auth_events_user_created_idx
  on public.auth_events (user_id, created_at desc);

alter table public.auth_events enable row level security;

drop policy if exists "read own auth events" on public.auth_events;
create policy "read own auth events" on public.auth_events
  for select using (auth.uid() = user_id);

drop policy if exists "insert own auth events" on public.auth_events;
create policy "insert own auth events" on public.auth_events
  for insert with check (auth.uid() = user_id);

grant select, insert on public.auth_events to authenticated;
