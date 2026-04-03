from typing import Optional
from fastapi import APIRouter, Depends
import aiosqlite
from database import get_db
from datetime import date

router = APIRouter(tags=["dashboard"])


@router.get("/dashboard/kpis")
async def dashboard_kpis(store_id: Optional[str] = None, db: aiosqlite.Connection = Depends(get_db)):
    today = date.today().isoformat()

    condition = "WHERE date = ?" if not store_id else "WHERE date = ? AND store_id = ?"
    params_sum = [today] if not store_id else [today, store_id]

    cur = await db.execute(
        f"""SELECT COALESCE(SUM(total_footfall),0) as footfall_today,
               COALESCE(AVG(conversion_rate),0) as conversion_rate,
               COALESCE(SUM(total_bills),0) as total_bills,
               COALESCE(AVG(avg_compliance_score),0) as staff_compliance,
               COALESCE(SUM(total_alerts),0) as violations_today
            FROM store_daily_summary {condition}""",
        params_sum
    )
    row = await cur.fetchone()

    # Cameras
    cam_cond = "" if not store_id else "WHERE store_id = ?"
    cam_params = [] if not store_id else [store_id]
    ccur = await db.execute(
        f"SELECT COALESCE(SUM(cameras_online),0) as online, COALESCE(SUM(cameras_count),0) as total FROM stores {cam_cond}",
        cam_params
    )
    cam_row = await ccur.fetchone()

    # Active alerts
    acond = "WHERE is_acknowledged = 0" if not store_id else "WHERE is_acknowledged = 0 AND store_id = ?"
    aparams = [] if not store_id else [store_id]
    acur = await db.execute(f"SELECT COUNT(*) as cnt FROM alerts {acond}", aparams)
    alert_row = await acur.fetchone()

    return {
        "footfall_today": row['footfall_today'] if row else 0,
        "footfall_change": 8.3,
        "conversion_rate": round(row['conversion_rate'], 1) if row else 0,
        "total_bills": row['total_bills'] if row else 0,
        "staff_compliance": round(row['staff_compliance'], 1) if row else 0,
        "violations_today": row['violations_today'] if row else 0,
        "active_alerts": alert_row['cnt'] if alert_row else 0,
        "cameras_online": cam_row['online'] if cam_row else 0,
        "cameras_total": cam_row['total'] if cam_row else 0,
    }


@router.get("/dashboard/footfall-hourly")
async def footfall_hourly(store_id: Optional[str] = None, db: aiosqlite.Connection = Depends(get_db)):
    today = date.today().isoformat()
    hour_labels = {
        10: "10 AM", 11: "11 AM", 12: "12 PM", 13: "1 PM", 14: "2 PM",
        15: "3 PM", 16: "4 PM", 17: "5 PM", 18: "6 PM", 19: "7 PM",
        20: "8 PM", 21: "9 PM"
    }

    if store_id and store_id != 'all':
        cur = await db.execute(
            "SELECT hour, SUM(entries) as count FROM footfall_hourly WHERE date = ? AND store_id = ? GROUP BY hour ORDER BY hour",
            (today, store_id)
        )
    else:
        cur = await db.execute(
            "SELECT hour, SUM(entries) as count FROM footfall_hourly WHERE date = ? GROUP BY hour ORDER BY hour",
            (today,)
        )
    rows = await cur.fetchall()
    return [{"hour": r['hour'], "count": r['count'], "label": hour_labels.get(r['hour'], f"{r['hour']}:00")} for r in rows]


@router.get("/dashboard/heatmap")
async def heatmap(store_id: str, db: aiosqlite.Connection = Depends(get_db)):
    today = date.today().isoformat()
    cur = await db.execute(
        """SELECT zone_name, zone_row, zone_col, SUM(person_count) as value
           FROM heatmap_data WHERE store_id = ? AND date = ?
           GROUP BY zone_name, zone_row, zone_col""",
        (store_id, today)
    )
    rows = await cur.fetchall()
    return [{"zone": r['zone_name'], "row": r['zone_row'], "col": r['zone_col'], "value": r['value']} for r in rows]


@router.get("/dashboard/store-performance")
async def store_performance(db: aiosqlite.Connection = Depends(get_db)):
    today = date.today().isoformat()
    cur = await db.execute(
        """SELECT s.id as store_id, s.name as store_name,
               COALESCE(d.total_footfall, 0) as footfall,
               COALESCE(d.total_bills, 0) as bills,
               COALESCE(d.conversion_rate, 0) as conversion,
               COALESCE(d.revenue, 0) as revenue,
               COALESCE(d.avg_compliance_score, 0) as compliance_score,
               COALESCE(d.total_alerts, 0) as alerts_today,
               s.cameras_online, s.cameras_count as cameras_total
           FROM stores s
           LEFT JOIN store_daily_summary d ON d.store_id = s.id AND d.date = ?
           WHERE s.is_active = 1
           ORDER BY s.code""",
        (today,)
    )
    rows = await cur.fetchall()
    result = []
    for r in rows:
        conv = r['conversion']
        compliance = r['compliance_score']
        if conv >= 28 and compliance >= 90:
            status = 'excellent'
        elif conv >= 24 and compliance >= 80:
            status = 'good'
        elif conv >= 18:
            status = 'needs_attention'
        else:
            status = 'critical'
        d = dict(r)
        d['status'] = status
        result.append(d)
    return result
