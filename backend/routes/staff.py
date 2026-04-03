from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
import aiosqlite
from database import get_db
from datetime import date, timedelta

router = APIRouter(tags=["staff"])


@router.get("/staff")
async def list_staff(store_id: Optional[str] = None, db: aiosqlite.Connection = Depends(get_db)):
    today = date.today().isoformat()
    if store_id:
        cur = await db.execute(
            """SELECT s.*, m.compliance_score, m.uniform_compliance, m.phone_violations as phone_violations_today,
               m.idle_minutes as idle_minutes_today, m.counter_presence, 1 as is_on_duty
               FROM staff s
               LEFT JOIN staff_daily_metrics m ON m.staff_id = s.id AND m.date = ?
               WHERE s.store_id = ? AND s.is_active = 1
               ORDER BY s.name""",
            (today, store_id)
        )
    else:
        cur = await db.execute(
            """SELECT s.*, m.compliance_score, m.uniform_compliance, m.phone_violations as phone_violations_today,
               m.idle_minutes as idle_minutes_today, m.counter_presence, 1 as is_on_duty
               FROM staff s
               LEFT JOIN staff_daily_metrics m ON m.staff_id = s.id AND m.date = ?
               WHERE s.is_active = 1
               ORDER BY s.store_id, s.name""",
            (today,)
        )
    rows = await cur.fetchall()
    return [dict(r) for r in rows]


@router.get("/staff/{staff_id}")
async def get_staff_detail(staff_id: str, db: aiosqlite.Connection = Depends(get_db)):
    cur = await db.execute("SELECT * FROM staff WHERE id = ?", (staff_id,))
    row = await cur.fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Staff member not found")
    member = dict(row)

    metrics = []
    for i in range(7):
        day = (date.today() - timedelta(days=i)).isoformat()
        mcur = await db.execute(
            "SELECT * FROM staff_daily_metrics WHERE staff_id = ? AND date = ?",
            (staff_id, day)
        )
        mrow = await mcur.fetchone()
        if mrow:
            metrics.append(dict(mrow))

    member['metrics_7d'] = metrics
    return member
