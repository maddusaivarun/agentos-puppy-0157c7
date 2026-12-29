-- Additive migration for existing AgentOS accounts. Scheduled jobs are private.
alter table public.agent_reviews add column attempts int not null default 0,
 add column retry_at timestamptz, add column completed_at timestamptz;
create table public.review_tasks(
 review_id uuid references public.agent_reviews(id) on delete cascade,
 step smallint check(step between 1 and 5), title text not null, due timestamptz not null,
 done boolean not null default false, changed_at timestamptz not null default now(),
 primary key(review_id,step));
alter table public.review_tasks enable row level security;
revoke all on public.review_tasks from anon,authenticated,public;
grant select,update(done) on public.review_tasks to authenticated;
create policy private_tasks on public.review_tasks for all to authenticated
 using(exists(select 1 from public.agent_reviews r where r.id=review_id and r.owner=(select auth.uid())))
 with check(exists(select 1 from public.agent_reviews r where r.id=review_id and r.owner=(select auth.uid())));
create function agent_private.guard_step() returns trigger language plpgsql set search_path='' as $$
begin
 perform 1 from public.review_tasks where review_id=new.review_id order by step for update;
 if exists(select 1 from public.review_tasks where review_id=new.review_id and
 ((new.done and step<new.step and not done) or (not new.done and step>new.step and done))) then
 raise exception 'Complete tasks in order. Reopen in reverse order.'; end if;
 new.changed_at=now(); return new;
end $$;
create trigger step_order before update on public.review_tasks for each row execute function agent_private.guard_step();
create function agent_private.guard_review() returns trigger language plpgsql set search_path='' as $$
declare v jsonb; prev date; current_month date;
begin
 perform pg_advisory_xact_lock(hashtextextended(new.owner::text,0));
 if (select count(*) from public.agent_reviews where owner=new.owner and outcome is null)>=25 then raise exception 'Queue full';end if;
 if jsonb_typeof(new.payload->'rows') is distinct from 'array' or jsonb_array_length(new.payload->'rows') not between 2 and 120
 or length(btrim(new.goal))=0 or not isfinite(new.due) or new.due>now()+interval '1 year' or new.due<now()-interval '1 day'
 then raise exception 'Invalid schedule or ledger'; end if;
 for v in select value from jsonb_array_elements(new.payload->'rows') loop
 if coalesce(v->>'label','')!~'^[0-9]{4}-(0[1-9]|1[0-2])$' or
 exists(select 1 from unnest(array['val','cost','ads','leads','wins']) k where jsonb_typeof(v->k) is distinct from 'number' or
 v->>k !~ (case when k in ('wins','leads') then '^[0-9]{1,10}$' else '^[0-9]{1,12}([.][0-9]{1,2})?$' end))
 or (v->>'ads')::numeric>(v->>'cost')::numeric or (v->>'wins')::numeric>(v->>'leads')::numeric then raise exception 'Invalid ledger row';end if;
 current_month:=(v->>'label'||'-01')::date;
 if prev is not null and current_month<>prev+interval '1 month' then raise exception 'Nonconsecutive months';end if;
 prev:=current_month;
 end loop;
 return new;
end $$;
create trigger validate_review before insert on public.agent_reviews for each row execute function agent_private.guard_review();
create or replace function agent_private.process_reviews() returns void language plpgsql set search_path='' as $$
declare j record; r numeric; c numeric; leads numeric; wins numeric; ads numeric; n int; peak numeric; trend numeric;
 prior jsonb; decision text; hold_reason text;
begin
for j in select * from public.agent_reviews where outcome is null and due<=now() and coalesce(retry_at,due)<=now() order by due limit 50 for update skip locked loop
begin
select count(*),sum((v->>'val')::numeric),sum((v->>'cost')::numeric),sum((v->>'leads')::numeric),sum((v->>'wins')::numeric),sum((v->>'ads')::numeric),max((v->>'val')::numeric),regr_slope((v->>'val')::float8,i::float8) into n,r,c,leads,wins,ads,peak,trend from jsonb_array_elements(j.payload->'rows') with ordinality a(v,i);
if n<2 or n>120 or r is null or c is null then raise exception 'invalid'; end if;
select outcome into prior from public.agent_reviews where owner=j.owner and outcome ? 'Finance' and goal=j.goal order by completed_at desc nulls last limit 1;
decision:=case when r<c then 'Review losses before increasing spend' when wins=0 then 'Check conversion funnel' when trend<0 then 'Investigate declining revenue' else 'Review growth experiment' end;
hold_reason:=case when j.payload->'checks'='[true,true,true,true]'::jsonb then 'Self-reported controls only. Hold outreach pending evidence review.' else 'Hold outreach. Controls incomplete.' end;
insert into public.review_tasks(review_id,step,title,due)
select j.id,i,t,j.due+make_interval(days=>d) from (values (1,'Validate monthly figures',0),(2,'Review margin and forecast',1),(3,decision,2),(4,'Verify control evidence',3),(5,'Compare results and review decision',10)) as tasks(i,t,d);
update public.agent_reviews set attempts=attempts+1,completed_at=now(),retry_at=null,outcome=jsonb_build_object(
'processed',now(),'CEO',decision||'. '||hold_reason,
'Finance',jsonb_build_object('profit',r-c,'margin_pct',round(100*(r-c)/nullif(r,0),2),'next_month',round(greatest(0,r/n+trend*(n+1)/2),2),'prior_same_goal_profit',prior#>'{Finance,profit}'),
'Data Analyst',jsonb_build_object('months',n,'peak',peak,'monthly_slope',round(trend,2)),
'Marketing',jsonb_build_object('conversion_pct',round(100*wins/nullif(leads,0),2),'cost_per_win',round(ads/nullif(wins,0),2)),
'Compliance',hold_reason,'Project Manager',jsonb_build_object('review_due',j.due+interval '3 days','tasks',5),
'Communication',format('Internal update for %s. Operating result INR %s over %s months. %s. %s',j.goal,r-c,n,decision,hold_reason)) where id=j.id;
exception when others then
update public.agent_reviews set attempts=attempts+1,retry_at=now()+interval '2 minutes'*(attempts+1),
 outcome=case when attempts>=2 then jsonb_build_object('error','Review failed after three attempts','code',sqlstate) end where id=j.id;
end;
end loop;
end $$;
revoke all on function agent_private.guard_review(),agent_private.guard_step(),agent_private.process_reviews() from public,anon,authenticated;
