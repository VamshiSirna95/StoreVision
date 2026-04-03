from typing import Optional
from fastapi import APIRouter, Depends
import aiosqlite
from database import get_db
from datetime import date, timedelta

router = APIRouter(tags=["analytics"])


@router.get("/analytics/footfall-trend")
async def footfall_trend(days: int = 7, db: aiosqlite.Connection = Depends(get_db)):
    result = []
    for i in range(days - 1, -1, -1):
        day = (date.today() - timedelta(days=i)).isoformat()
        cur = await db.execute(
            "SELECT COALESCE(SUM(entries), 0) as total FROM footfall_hourly WHERE date = ?",
            (day,)
        )
        row = await cur.fetchone()
        result.append({"date": day, "footfall": row['total'] if row else 0})
    return result


@router.get("/analytics/conversion-trend")
async def conversion_trend(days: int = 7, db: aiosqlite.Connection = Depends(get_db)):
    result = []
    for i in range(days - 1, -1, -1):
        day = (date.today() - timedelta(days=i)).isoformat()
        cur = await db.execute(
            """SELECT COALESCE(AVG(conversion_rate), 0) as avg_conversion,
               COALESCE(SUM(total_bills), 0) as total_bills,
               COALESCE(SUM(total_footfall), 0) as total_footfall
               FROM store_daily_summary WHERE date = ?""",
            (day,)
        )
        row = await cur.fetchone()
        result.append({
            "date": day,
            "conversion": round(row['avg_conversion'], 1) if row else 0,
            "bills": row['total_bills'] if row else 0,
            "footfall": row['total_footfall'] if row else 0,
        })
    return result


@router.get("/analytics/demographics")
async def demographics():
    return {
        "gender": {"male": 42, "female": 58},
        "age_groups": [
            {"group": "18-24", "percentage": 18},
            {"group": "25-34", "percentage": 32},
            {"group": "35-44", "percentage": 27},
            {"group": "45-54", "percentage": 15},
            {"group": "55+",   "percentage": 8},
        ]
    }
