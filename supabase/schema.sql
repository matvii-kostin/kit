-- Study Mini App — схема PostgreSQL для Supabase
-- Вставь и выполни в: Supabase Dashboard → SQL Editor → New query → Run
-- PDF остаются в Storage (бакет materials); сюда только метаданные.

-- ---------------------------------------------------------------------------
-- Таблицы
-- ---------------------------------------------------------------------------

create table if not exists public.courses (
  id text primary key,
  name text not null,
  created_at timestamptz not null default now()
);

create table if not exists public.materials (
  id text primary key,                          -- например bs_vl_01
  course_id text not null references public.courses (id) on delete cascade,
  local_id text not null,                       -- vl_01 / ub_01 / tut_01
  type text not null check (type in ('vorlesung', 'ubung', 'tutorium')),
  title text not null,
  summary text,
  file_url text not null,
  topics jsonb not null default '[]'::jsonb,
  sort_order int not null default 0
);

create index if not exists materials_course_id_idx on public.materials (course_id);
create index if not exists materials_type_idx on public.materials (type);

create table if not exists public.ubungsblatter (
  id text primary key,                          -- например bs_blatt_01
  course_id text not null references public.courses (id) on delete cascade,
  number int not null,
  title text not null,
  blatt_url text not null,
  solution_url text,
  overview text,
  tasks jsonb not null default '[]'::jsonb
);

create index if not exists ubungsblatter_course_id_idx on public.ubungsblatter (course_id);
create unique index if not exists ubungsblatter_course_number_uidx
  on public.ubungsblatter (course_id, number);

-- ---------------------------------------------------------------------------
-- Row Level Security — публичное чтение через anon / publishable key
-- ---------------------------------------------------------------------------

alter table public.courses enable row level security;
alter table public.materials enable row level security;
alter table public.ubungsblatter enable row level security;

-- Пересоздание политик (идемпотентно при повторном запуске скрипта)
drop policy if exists "Public read courses" on public.courses;
drop policy if exists "Public read materials" on public.materials;
drop policy if exists "Public read ubungsblatter" on public.ubungsblatter;

create policy "Public read courses"
  on public.courses
  for select
  to anon, authenticated
  using (true);

create policy "Public read materials"
  on public.materials
  for select
  to anon, authenticated
  using (true);

create policy "Public read ubungsblatter"
  on public.ubungsblatter
  for select
  to anon, authenticated
  using (true);

-- Запись только через service role (обходит RLS) — сидер / бэкенд.

-- ---------------------------------------------------------------------------
-- Privileges for PostgREST roles (без этого — permission denied / 42501)
-- ---------------------------------------------------------------------------

grant usage on schema public to anon, authenticated, service_role;

grant select on table public.courses to anon, authenticated, service_role;
grant select on table public.materials to anon, authenticated, service_role;
grant select on table public.ubungsblatter to anon, authenticated, service_role;

grant insert, update, delete on table public.courses to service_role;
grant insert, update, delete on table public.materials to service_role;
grant insert, update, delete on table public.ubungsblatter to service_role;
