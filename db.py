import asyncpg
from typing import Optional, Sequence
from datetime import datetime
import config

_pool: Optional[asyncpg.pool.Pool] = None

async def init_pool():
    global _pool
    if _pool is None:
        _pool = await asyncpg.create_pool(dsn=config.PG_DSN, min_size=1, max_size=10)
    return _pool

async def fetch_tags(limit: int = 100, offset: int = 0) -> Sequence[asyncpg.Record]:
    pool = await init_pool()
    async with pool.acquire() as conn:
        return await conn.fetch(
            "select id, name, description, unit from tags order by name limit $1 offset $2",
            limit, offset
        )

async def fetch_events(limit: int = 100, offset: int = 0) -> Sequence[asyncpg.Record]:
    pool = await init_pool()
    async with pool.acquire() as conn:
        return await conn.fetch(
            "select id, ts, source, kind, message, severity from events order by ts desc limit $1 offset $2",
            limit, offset
        )

async def fetch_trend(
    tag: str,
    frm: datetime,
    to: datetime,
    bucket_sec: int,
    page: int,
    page_size: int
) -> Sequence[asyncpg.Record]:
    pool = await init_pool()
    async with pool.acquire() as conn:
        query = (
            "with t as ("
            " select s.ts, s.value_double"
            " from samples s"
            " join tags t on t.id = s.tag_id"
            " where t.name = $1"
            " and s.ts >= $2 and s.ts < $3"
            " and s.value_double is not null"
            " )"
            " select"
            " to_timestamp(floor(extract(epoch from ts) / $4) * $4) at time zone 'utc' as bucket,"
            " min(value_double) as min_val,"
            " max(value_double) as max_val,"
            " avg(value_double) as avg_val,"
            " count(*) as cnt"
            " from t"
            " group by bucket"
            " order by bucket"
            " limit $5 offset $6"
        )
        return await conn.fetch(
            query,
            tag, frm, to, bucket_sec, page_size, page * page_size
        )

async def insert_sample(name: str, value: float, ts: datetime):
    pool = await init_pool()
    async with pool.acquire() as conn:
        async with conn.transaction():
            tag_row = await conn.fetchrow("select id from tags where name = $1", name)
            if not tag_row:
                tag_row = await conn.fetchrow(
                    "insert into tags(name) values($1) returning id",
                    name
                )
            tag_id = tag_row["id"]
            await conn.execute(
                "insert into samples(ts, tag_id, value_double) values($1,$2,$3) on conflict do nothing",
                ts, tag_id, value
            )

async def insert_event(source: str, kind: str, message: str, severity: int, ts: datetime):
    pool = await init_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            "insert into events(ts, source, kind, message, severity) values($1,$2,$3,$4,$5)",
            ts, source, kind, message, severity
        )
