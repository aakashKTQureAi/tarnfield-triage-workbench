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
