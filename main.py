from datetime import datetime, timedelta
from typing import Optional

from fastapi import FastAPI, Query, HTTPException
from fastapi.responses import JSONResponse
import uvicorn

import db

app = FastAPI(title="industrial-telemetry-historian")

@app.on_event("startup")
async def startup():
    await db.init_pool()

@app.get("/tags")
async def list_tags(
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
):
    rows = await db.fetch_tags(limit=limit, offset=offset)
    return [
        {
            "id": r["id"],
            "name": r["name"],
            "description": r["description"],
            "unit": r["unit"],
        }
        for r in rows
    ]

@app.get("/events")
async def list_events(
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
):
    rows = await db.fetch_events(limit=limit, offset=offset)
    return [
        {
            "id": r["id"],
            "ts": r["ts"].isoformat(),
            "source": r["source"],
            "kind": r["kind"],
            "message": r["message"],
            "severity": r["severity"],
        }
        for r in rows
    ]

@app.get("/trend")
async def trend(
    tag: str,
    frm: Optional[datetime] = None,
    to: Optional[datetime] = None,
    bucket: int = Query(60, ge=1, le=86400),
    page: int = Query(0, ge=0),
    page_size: int = Query(500, ge=1, le=2000),
):
    if not frm:
        frm = datetime.utcnow() - timedelta(hours=1)
    if not to:
        to = datetime.utcnow()
    if frm >= to:
        raise HTTPException(400, "invalid time range")

    rows = await db.fetch_trend(tag, frm, to, bucket, page, page_size)
    return [
        {
            "bucket": r["bucket"].isoformat(),
            "min": r["min_val"],
            "max": r["max_val"],
            "avg": r["avg_val"],
            "count": r["cnt"],
        }
        for r in rows
    ]

@app.get("/healthz")
async def healthz():
    return JSONResponse({"status": "ok"})

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8080)
