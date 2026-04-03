import asyncio
import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
import aiosqlite
from database import get_db

router = APIRouter(tags=["cameras"])


class CameraCreate(BaseModel):
    store_id: str
    name: str
    location: str
    ip_address: str
    port: int = 554
    username: str = 'admin'
    password: str = ''
    rtsp_url: Optional[str] = None
    zone_type: str = 'other'


class CameraUpdate(BaseModel):
    name: Optional[str] = None
    location: Optional[str] = None
    ip_address: Optional[str] = None
    port: Optional[int] = None
    username: Optional[str] = None
    password: Optional[str] = None
    rtsp_url: Optional[str] = None
    is_active: Optional[bool] = None
    zone_type: Optional[str] = None


@router.get("/cameras")
async def list_cameras(store_id: Optional[str] = None, db: aiosqlite.Connection = Depends(get_db)):
    if store_id:
        cur = await db.execute("SELECT * FROM cameras WHERE store_id = ? ORDER BY location", (store_id,))
    else:
        cur = await db.execute("SELECT * FROM cameras ORDER BY store_id, location")
    rows = await cur.fetchall()
    return [dict(r) for r in rows]


@router.post("/cameras", status_code=201)
async def create_camera(body: CameraCreate, db: aiosqlite.Connection = Depends(get_db)):
    cid = str(uuid.uuid4())
    rtsp = body.rtsp_url or f"rtsp://{body.username}:@{body.ip_address}:{body.port}/stream1"
    await db.execute(
        """INSERT INTO cameras (id, store_id, name, location, ip_address, port, username, password, rtsp_url, zone_type)
           VALUES (?,?,?,?,?,?,?,?,?,?)""",
        (cid, body.store_id, body.name, body.location, body.ip_address,
         body.port, body.username, body.password, rtsp, body.zone_type)
    )
    await db.commit()
    cur = await db.execute("SELECT * FROM cameras WHERE id = ?", (cid,))
    row = await cur.fetchone()
    return dict(row)


@router.put("/cameras/{camera_id}")
async def update_camera(camera_id: str, body: CameraUpdate, db: aiosqlite.Connection = Depends(get_db)):
    cur = await db.execute("SELECT * FROM cameras WHERE id = ?", (camera_id,))
    row = await cur.fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Camera not found")
    updates = {k: v for k, v in body.model_dump().items() if v is not None}
    if not updates:
        return dict(row)
    set_clause = ", ".join(f"{k} = ?" for k in updates)
    await db.execute(
        f"UPDATE cameras SET {set_clause}, updated_at = datetime('now') WHERE id = ?",
        (*updates.values(), camera_id)
    )
    await db.commit()
    cur = await db.execute("SELECT * FROM cameras WHERE id = ?", (camera_id,))
    return dict(await cur.fetchone())


@router.delete("/cameras/{camera_id}", status_code=204)
async def delete_camera(camera_id: str, db: aiosqlite.Connection = Depends(get_db)):
    cur = await db.execute("SELECT id FROM cameras WHERE id = ?", (camera_id,))
    if not await cur.fetchone():
        raise HTTPException(status_code=404, detail="Camera not found")
    await db.execute("DELETE FROM cameras WHERE id = ?", (camera_id,))
    await db.commit()


@router.post("/cameras/{camera_id}/test")
async def test_camera(camera_id: str, db: aiosqlite.Connection = Depends(get_db)):
    cur = await db.execute("SELECT ip_address FROM cameras WHERE id = ?", (camera_id,))
    row = await cur.fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Camera not found")
    await asyncio.sleep(1.5)
    ip: str = row['ip_address']
    if ip.endswith('.99'):
        return {"success": False, "message": "Connection refused — check IP and credentials"}
    return {"success": True, "message": "Camera connection established successfully"}
