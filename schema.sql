-- timescale / postgres schema sketch

create table if not exists tags (
  id serial primary key,
  name text not null unique,
  description text,
  unit text,
  created_at timestamptz default now()
);

create table if not exists samples (
  ts timestamptz not null,
  tag_id int not null references tags(id),
  value_double double precision,
  value_text text,
  status int default 0,
  primary key (ts, tag_id)
);

-- select create_hypertable('samples', 'ts', if_not_exists => true);

create index if not exists idx_samples_tag_ts on samples(tag_id, ts desc);

create table if not exists events (
  id bigserial primary key,
  ts timestamptz not null default now(),
  source text not null,
  kind text not null,
  message text not null,
  severity int default 0
);
