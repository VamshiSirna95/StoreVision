import aiosqlite
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'storevision.db')


async def get_db():
    db = await aiosqlite.connect(DB_PATH)
    db.row_factory = aiosqlite.Row
    try:
        yield db
    finally:
        await db.close()


async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.executescript("""
            CREATE TABLE IF NOT EXISTS stores (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                code TEXT NOT NULL UNIQUE,
                address TEXT,
                city TEXT DEFAULT 'Hyderabad',
                cameras_count INTEGER DEFAULT 0,
                cameras_online INTEGER DEFAULT 0,
                is_active INTEGER DEFAULT 1,
                created_at TEXT DEFAULT (datetime('now')),
                updated_at TEXT DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS cameras (
                id TEXT PRIMARY KEY,
                store_id TEXT NOT NULL REFERENCES stores(id),
                name TEXT NOT NULL,
                location TEXT NOT NULL,
                ip_address TEXT NOT NULL,
                port INTEGER DEFAULT 554,
                username TEXT DEFAULT 'admin',
                password TEXT DEFAULT '',
                rtsp_url TEXT,
                is_active INTEGER DEFAULT 1,
                is_online INTEGER DEFAULT 1,
                last_seen TEXT,
                zone_type TEXT DEFAULT 'other',
                created_at TEXT DEFAULT (datetime('now')),
                updated_at TEXT DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS alerts (
                id TEXT PRIMARY KEY,
                store_id TEXT NOT NULL REFERENCES stores(id),
                camera_id TEXT REFERENCES cameras(id),
                type TEXT NOT NULL,
                severity TEXT NOT NULL DEFAULT 'info',
                title TEXT NOT NULL,
                description TEXT,
                timestamp TEXT DEFAULT (datetime('now')),
                is_acknowledged INTEGER DEFAULT 0,
                acknowledged_by TEXT,
                acknowledged_at TEXT,
                snapshot_url TEXT
            );

            CREATE TABLE IF NOT EXISTS staff (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                employee_code TEXT NOT NULL UNIQUE,
                store_id TEXT NOT NULL REFERENCES stores(id),
                department TEXT DEFAULT 'Sales',
                designation TEXT DEFAULT 'Sales Executive',
                photo_url TEXT,
                is_active INTEGER DEFAULT 1,
                created_at TEXT DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS staff_daily_metrics (
                id TEXT PRIMARY KEY,
                staff_id TEXT NOT NULL REFERENCES staff(id),
                date TEXT NOT NULL,
                compliance_score REAL DEFAULT 0,
                uniform_compliance REAL DEFAULT 100,
                phone_violations INTEGER DEFAULT 0,
                idle_minutes INTEGER DEFAULT 0,
                counter_presence REAL DEFAULT 100,
                customers_attended INTEGER DEFAULT 0,
                UNIQUE(staff_id, date)
            );

            CREATE TABLE IF NOT EXISTS footfall_hourly (
                id TEXT PRIMARY KEY,
                store_id TEXT NOT NULL REFERENCES stores(id),
                date TEXT NOT NULL,
                hour INTEGER NOT NULL,
                entries INTEGER DEFAULT 0,
                exits INTEGER DEFAULT 0,
                UNIQUE(store_id, date, hour)
            );

            CREATE TABLE IF NOT EXISTS heatmap_data (
                id TEXT PRIMARY KEY,
                store_id TEXT NOT NULL REFERENCES stores(id),
                date TEXT NOT NULL,
                hour INTEGER NOT NULL,
                zone_name TEXT NOT NULL,
                zone_row INTEGER,
                zone_col INTEGER,
                person_count INTEGER DEFAULT 0,
                avg_dwell_seconds REAL DEFAULT 0,
                UNIQUE(store_id, date, hour, zone_name)
            );

            CREATE TABLE IF NOT EXISTS store_daily_summary (
                id TEXT PRIMARY KEY,
                store_id TEXT NOT NULL REFERENCES stores(id),
                date TEXT NOT NULL,
                total_footfall INTEGER DEFAULT 0,
                total_bills INTEGER DEFAULT 0,
                conversion_rate REAL DEFAULT 0,
                revenue REAL DEFAULT 0,
                avg_compliance_score REAL DEFAULT 0,
                total_alerts INTEGER DEFAULT 0,
                UNIQUE(store_id, date)
            );

            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT,
                updated_at TEXT DEFAULT (datetime('now'))
            );
        """)
        await db.commit()
