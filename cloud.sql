create extension if not exists pg_cron;
create table public.agent_reviews(
 id uuid primary key default gen_random_uuid(), owner uuid not null default auth.uid() references auth.users(id) on delete cascade,
 goal text not null check(length(goal) between 1 and 400), due timestamptz not null default now(), created timestamptz default now(),
 payload jsonb not null check(jsonb_typeof(payload)='object' and octet_length(payload::text)<200000),
 outcome jsonb);
create index agent_owner on public.agent_reviews(owner,created desc);
create index agent_due on public.agent_reviews(due) where outcome is null;
alter table public.agent_reviews enable row level security;
revoke all on public.agent_reviews from public,anon,authenticated;
grant select,delete on public.agent_reviews to authenticated;
grant insert(goal,due,payload) on public.agent_reviews to authenticated;
create policy own on public.agent_reviews for all to authenticated using(owner=(select auth.uid())) with check(owner=(select auth.uid()));
create schema if not exists agent_private;
revoke all on schema agent_private from public,anon,authenticated;
create function agent_private.process_reviews() returns void language plpgsql set search_path='' as $$
declare j record; r numeric; c numeric; leads numeric; wins numeric; ads numeric; n int; peak numeric; trend numeric;
begin
for j in select * from public.agent_reviews where outcome is null and due<=now() order by due limit 50 for update skip locked loop
begin
select count(*),sum((v->>'val')::numeric),sum((v->>'cost')::numeric),sum((v->>'leads')::numeric),sum((v->>'wins')::numeric),sum((v->>'ads')::numeric),max((v->>'val')::numeric),regr_slope((v->>'val')::float8,i::float8) into n,r,c,leads,wins,ads,peak,trend from jsonb_array_elements(j.payload->'rows') with ordinality a(v,i);
if n<2 or n>120 or r is null or c is null then raise exception 'invalid'; end if;
update public.agent_reviews set outcome=jsonb_build_object('processed',now(),'CEO',case when r<c then 'Review losses' when wins=0 then 'Check conversion funnel' else 'Review growth experiment' end,'Finance',jsonb_build_object('profit',r-c,'next_month',round(greatest(0,r/n+trend*(n+1)/2),2)),'Data Analyst',jsonb_build_object('months',n,'peak',peak),'Marketing',jsonb_build_object('conversion_pct',round(100*wins/nullif(leads,0),2),'cost_per_win',round(ads/nullif(wins,0),2)),'Compliance',case when j.payload->'checks'='[true,true,true,true]'::jsonb then 'Self-reported checks complete' else 'Hold outreach' end,'Project Manager',jsonb_build_object('review_due',j.due+interval '3 days'),'Communication',format('Internal update: operating result INR %s for %s months. Review required.',r-c,n)) where id=j.id;
exception when others then update public.agent_reviews set outcome='{"error":"Invalid ledger"}'::jsonb where id=j.id;
end;
end loop;
end $$;
revoke execute on function agent_private.process_reviews() from public,anon,authenticated;
select cron.schedule('agentos-reviews','* * * * *','select agent_private.process_reviews()');
