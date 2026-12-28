-- Run once on a new project. Replace the UUID below with your owner account UUID.
create table public.agentos_reports (
 id uuid primary key,
 owner uuid not null references auth.users(id),
 report jsonb not null
);
alter table public.agentos_reports enable row level security;
revoke all on public.agentos_reports from anon, authenticated;
grant select, insert, update on public.agentos_reports to authenticated;
create policy owner_only on public.agentos_reports for all to authenticated
using (owner = auth.uid() and owner = '00000000-0000-0000-0000-000000000000'::uuid)
with check (owner = auth.uid() and owner = '00000000-0000-0000-0000-000000000000'::uuid);
