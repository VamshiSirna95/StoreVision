from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
import aiosqlite
from database import get_db
from datetime import datetime

router = APIRouter(tags=["alerts"])


@router.get("/alerts")
async def list_alerts(
    store_id: Optional[str] = None,
    severity: Optional[str] = None,
    acknowledged: Optional[bool] = None,
    db: aiosqlite.Connection = Depends(get_db)
):
    conditions = []
    params: list = []
    if store_id:
        conditions.append("store_id = ?")
        params.append(store_id)
    if severity:
        conditions.append("severity = ?")
        params.append(severity)
    if acknowledged is not None:
        conditions.append("is_acknowledged = ?")
        params.append(1 if acknowledged else 0)
    where = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    cur = await db.execute(
        f"SELECT * FROM alerts {where} ORDER BY timestamp DESC LIMIT 200",
        params
    )
    rows = await cur.fetchall()
    return [dict(r) for r in rows]


@router.put("/alerts/{alert_id}/acknowledge")
async def acknowledge_alert(
    alert_id: str,
    acknowledged_by: Optional[str] = "Admin",
    db: aiosqlite.Connection = Depends(get_db)
):
    cur = await db.execute("SELECT id FROM alerts WHERE id = ?", (alert_id,))
    if not await cur.fetchone():
        raise HTTPException(status_code=404, detail="Alert not found")
    await db.execute(
        """UPDATE alerts SET is_acknowledged = 1, acknowledged_by = ?, acknowledged_at = ?
           WHERE id = ?""",
        (acknowledged_by, datetime.now().isoformat(), alert_id)
    )
    await db.commit()
    cur = await db.execute("SELECT * FROM alerts WHERE id = ?", (alert_id,))
    return dict(await cur.fetchone())
