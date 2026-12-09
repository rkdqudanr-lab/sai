-- Run in a NEW dedicated SAI Supabase project.
create table if not exists public.sai_rooms (
  code text primary key check (code ~ '^[A-Z2-9]{6}$'),
  version bigint not null default 0,
  state jsonb not null,
  updated_at timestamptz not null default now()
);
create index if not exists sai_rooms_updated_at_idx on public.sai_rooms(updated_at);
alter table public.sai_rooms enable row level security;
revoke all on table public.sai_rooms from public, anon, authenticated;
grant select, insert, update, delete on table public.sai_rooms to service_role;
-- Optional: run periodically in SQL Editor or schedule with Supabase Cron.
-- delete from public.sai_rooms where updated_at < now() - interval '1 day';
