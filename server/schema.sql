create table if not exists people(
 email text primary key, name text not null, phone text, role text not null,
 active boolean default false, invite text unique, expires timestamptz);
create table if not exists sessions(
 token text primary key, email text references people, expires timestamptz not null);
create table if not exists challenges(
 id text primary key, email text, code text, attempts integer default 0,
 profile jsonb, created timestamptz default now());
create table if not exists cases(
 id text primary key, broker text references people, owner_email text references people,
 body jsonb not null, version int default 0, created timestamptz default now());
alter table cases add column if not exists assistant_email text references people;
create table if not exists documents(
 id text primary key, cid text references cases, actor text references people,
 filename text, mime text, content bytea, facts jsonb, created timestamptz default now());
create table if not exists events(
 seq bigserial primary key, cid text references cases, actor text, kind text,
 snapshot jsonb, created timestamptz default clock_timestamp());
create or replace function deny_changes() returns trigger language plpgsql as $$
begin raise exception 'Append-only record'; end $$;
create or replace trigger permanent before update or delete or truncate on events
 for each statement execute function deny_changes();
create or replace trigger originals before update or delete or truncate on documents
 for each statement execute function deny_changes();
create table if not exists alerts(
 id bigserial primary key, cid text references cases, email text, message text, seen boolean default false);
create table if not exists jobs(
 id text primary key, kind text, cid text, payload jsonb, status text default 'pending',
 attempts integer default 0, due timestamptz default now(), receipt text);
create table if not exists examples(
 id text primary key, cid text, reason text, outcome text, data jsonb,
 status text default 'Unreviewed', tags text[] default '{}', added date default current_date);
create table if not exists samples(
 id bigserial primary key, author text, choices text[], result jsonb, created timestamptz default now());
create table if not exists counters(id text primary key, amount int default 0);
create table if not exists evaluation_holdouts(
 cid text primary key references cases, actor text references people, created timestamptz default now());
create index if not exists approved_example_operations on examples
 using gin(to_tsvector('simple',coalesce(data->'case'->>'operations',''))) where status='Approved';

alter table examples add column if not exists search_description text not null default '';
create or replace view precedent_corpus as
 select e.id,e.cid,e.outcome,e.added,e.search_description,
        e.data->'case'->>'operations' as operations,e.data->'case'->>'coverage' as coverage
 from examples e
 left join cases c on c.id=e.cid
 left join evaluation_holdouts h on h.cid=e.cid
 where e.status='Approved' and e.outcome in ('Quote','Decline','Refer') and h.cid is null
   and (e.reason='Historical' and e.cid is null or
        c.body->>'stage'='Decision made' and coalesce(c.body->>'sent','')<>''
        and c.body->'reviews'->-1->>'time'=e.data->'review'->>'time'
        and c.body->'reviews'->-1->>'choice'=e.outcome);
create table if not exists precedent_embeddings(
 example_id text references examples(id) on delete cascade, model text, description text not null,
 vector real[], attempts integer not null default 0, due timestamptz not null default now(),
 primary key(example_id,model));
create index if not exists pending_precedent_embeddings
 on precedent_embeddings(model,due) where vector is null;
create table if not exists embedding_reconciliation(
 model text primary key, next_due timestamptz not null);

create table if not exists live_retrieval_settings(
 singleton boolean primary key default true check(singleton), hybrid_disabled boolean not null default false);
insert into live_retrieval_settings(singleton) values(true) on conflict do nothing;

create table if not exists reviewer_access(
 token text primary key, credential text not null, expires timestamptz not null);
alter table sessions add column if not exists reviewer_access_token text references reviewer_access(token) on delete cascade;
create table if not exists reviewer_login_attempts(
 client text primary key, attempts integer not null, resets timestamptz not null);

create table if not exists underwriting_guides(
 id bigserial primary key, actor text not null, rules text not null, created timestamptz not null default now());
create or replace trigger guide_history before update or delete or truncate on underwriting_guides
 for each statement execute function deny_changes();

create table if not exists ai_configurations(
 id bigserial primary key, actor text not null, settings jsonb not null, created timestamptz not null default now());
create or replace trigger ai_configuration_history before update or delete or truncate on ai_configurations
 for each statement execute function deny_changes();
