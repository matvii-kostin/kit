-- Права для PostgREST (anon / authenticated / service_role)
-- Выполни в SQL Editor после schema.sql, если видишь permission denied / 42501

grant usage on schema public to anon, authenticated, service_role;

grant select on table public.courses to anon, authenticated, service_role;
grant select on table public.materials to anon, authenticated, service_role;
grant select on table public.ubungsblatter to anon, authenticated, service_role;

grant insert, update, delete on table public.courses to service_role;
grant insert, update, delete on table public.materials to service_role;
grant insert, update, delete on table public.ubungsblatter to service_role;
