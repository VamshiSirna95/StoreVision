from fastapi import APIRouter, Depends, HTTPException
import aiosqlite
from database import get_db

router = APIRouter(tags=["stores"])


def row_to_dict(row):
    return dict(row) if row else None


@router.get("/stores")
async def list_stores(db: aiosqlite.Connection = Depends(get_db)):
    cur = await db.execute("SELECT * FROM stores ORDER BY code")
    rows = await cur.fetchall()
    return [dict(r) for r in rows]


@router.get("/stores/{store_id}")
async def get_store(store_id: str, db: aiosqlite.Connection = Depends(get_db)):
    cur = await db.execute("SELECT * FROM stores WHERE id = ?", (store_id,))
    row = await cur.fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Store not found")
    return dict(row)
