import aiosqlite
import uuid
import random
from datetime import datetime, date, timedelta
from database import DB_PATH

STORES = [
    {'code': 'KMF-AMP', 'name': 'K.M. Fashions — Ameerpet',    'address': 'Ameerpet Main Road, Hyderabad'},
    {'code': 'KMF-KPT', 'name': 'K.M. Fashions — Kothapet',    'address': 'Kothapet X Roads, Hyderabad'},
    {'code': 'KMF-BDP', 'name': 'K.M. Fashions — Boduppal',    'address': 'Boduppal Main Road, Hyderabad'},
    {'code': 'KMF-ASR', 'name': 'K.M. Fashions — AS Rao Nagar','address': 'AS Rao Nagar, Hyderabad'},
    {'code': 'MGBT-NKP','name': 'Mangalagowri — Nampally',      'address': 'Nampally Station Road, Hyderabad'},
    {'code': 'MGBT-SPR','name': 'Mangalagowri — Shapur',        'address': 'Shapur Nagar, Hyderabad'},
    {'code': 'MGBT-MKP','name': 'Mangalagowri — Musheerabad',   'address': 'Musheerabad, Hyderabad'},
]

CAMERA_LOCATIONS = [
    ('Entrance',          'entrance',   '192.168.1.101'),
    ('Sarees Section',    'section',    '192.168.1.102'),
    ('Kurtis Section',    'section',    '192.168.1.103'),
    ('Men\'s Wear',       'section',    '192.168.1.104'),
    ('Kids Section',      'section',    '192.168.1.105'),
    ('Billing Counter 1', 'billing',    '192.168.1.106'),
    ('Billing Counter 2', 'billing',    '192.168.1.107'),
    ('Stockroom',         'stockroom',  '192.168.1.108'),
]

KMF_NAMES = [
    'Ravi Kumar', 'Suresh Reddy', 'Priya Sharma', 'Anitha Devi', 'Kiran Babu',
    'Lakshmi Rao', 'Venkat Naidu', 'Divya Kumari', 'Rajesh Gupta', 'Pooja Singh',
    'Naresh Yadav', 'Sunita Patel', 'Mahesh Varma', 'Geeta Nair', 'Arun Teja',
    'Sravani Reddy', 'Praveen Kumar', 'Asha Latha', 'Deepak Rao', 'Swathi Devi',
    'Ramesh Babu', 'Kavitha Reddy', 'Sunil Kumar', 'Meena Kumari', 'Ajay Sharma',
    'Padma Latha', 'Vinod Kumar', 'Radha Devi', 'Srinivas Rao', 'Jyothi Nair',
    'Harish Reddy', 'Usha Rani', 'Santosh Kumar', 'Bhavani Devi', 'Ganesh Babu',
    'Rekha Kumari', 'Vijay Kumar', 'Nirmala Devi', 'Prasad Rao', 'Saritha Reddy',
    'Balaji Kumar', 'Sujatha Devi', 'Mohan Reddy', 'Hema Latha', 'Nagaraju Rao',
]

MGBT_NAMES = [
    'Abdul Razak', 'Fatima Begum', 'Mohammed Salim', 'Zainab Khatoon', 'Irfan Khan',
    'Naseema Bibi', 'Shaikh Alam', 'Rukhsar Parveen', 'Waseem Ahmed', 'Saba Sultana',
    'Asif Ali', 'Reshma Banu', 'Imran Sheikh', 'Hasina Begum', 'Tariq Hussain',
    'Raheela Khatoon', 'Shahid Khan', 'Mumtaz Begum', 'Iqbal Ahmed', 'Nafeesa Banu',
    'Faisal Malik', 'Shirin Banu', 'Khalid Ansari', 'Mehnaz Begum', 'Javed Akhtar',
    'Sakina Khatoon', 'Bilal Hussain', 'Afreen Begum', 'Kamran Ali', 'Gulnaz Khatoon',
    'Tanveer Ahmed', 'Zeenat Parveen', 'Salman Sheikh',
]

ALERT_TEMPLATES = [
    ('staff_phone',        'warning',  'Staff Using Phone',           'Staff member observed using personal phone during duty hours'),
    ('counter_unmanned',   'critical', 'Billing Counter Unmanned',    'Billing counter left unattended for more than 5 minutes'),
    ('customer_unattended','warning',  'Customer Unattended',         'Customer waiting for assistance, no staff nearby'),
    ('queue_long',         'warning',  'Long Queue at Billing',       'Queue at billing counter exceeds 8 customers'),
    ('camera_offline',     'critical', 'Camera Offline',              'Camera connection lost, feed unavailable'),
    ('staff_idle',         'info',     'Staff Idle Alert',            'Staff member idle for more than 15 minutes'),
    ('compliance',         'info',     'Uniform Non-compliance',      'Staff member not in proper uniform'),
    ('security',           'critical', 'Unauthorized Access Detected','Motion detected in restricted stockroom area after hours'),
]

HEATMAP_ZONES = [
    ('Entrance',     0, 0),
    ('Sarees',       0, 1),
    ('Kurtis',       0, 2),
    ('Men\'s',       0, 3),
    ('Kids',         1, 0),
    ('Accessories',  1, 1),
    ('Billing',      1, 2),
    ('Trial Rooms',  1, 3),
]


def _uid():
    return str(uuid.uuid4())


def _footfall_for_hour(hour: int) -> int:
    """Realistic footfall curve — peaks at 5-7 PM."""
    if hour < 10 or hour > 21:
        return 0
    base = {10: 8, 11: 14, 12: 20, 13: 25, 14: 22, 15: 28, 16: 35,
            17: 55, 18: 65, 19: 60, 20: 42, 21: 18}
    return base.get(hour, 10) + random.randint(-3, 5)


async def seed_mock_data():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row

        # Only seed if empty
        cur = await db.execute("SELECT COUNT(*) as cnt FROM stores")
        row = await cur.fetchone()
        if row and row['cnt'] > 0:
            return

        today = date.today().isoformat()
        now_dt = datetime.now()

        # ── Stores ──────────────────────────────────────────────────────────
        store_ids = {}
        for s in STORES:
            sid = _uid()
            store_ids[s['code']] = sid
            await db.execute(
                "INSERT INTO stores (id, name, code, address, city, cameras_count, cameras_online) VALUES (?,?,?,?,?,?,?)",
                (sid, s['name'], s['code'], s['address'], 'Hyderabad', 8, 7 if s['code'] == 'MGBT-SPR' else 8)
            )

        # ── Cameras ──────────────────────────────────────────────────────────
        camera_ids: list[str] = []
        store_camera_map: dict[str, list[str]] = {k: [] for k in store_ids}
        for code, sid in store_ids.items():
            subnet = f"192.168.{list(store_ids.keys()).index(code) + 1}"
            for i, (loc, zone_type, _) in enumerate(CAMERA_LOCATIONS):
                cid = _uid()
                ip = f"{subnet}.{100 + i + 1}"
                is_online = 0 if (code == 'MGBT-SPR' and loc == 'Entrance') else 1
                rtsp = f"rtsp://admin:@{ip}:554/stream1"
                await db.execute(
                    """INSERT INTO cameras (id, store_id, name, location, ip_address, port, username,
                       password, rtsp_url, is_active, is_online, last_seen, zone_type)
                       VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (cid, sid, f"CAM-{code}-{i+1:02d}", loc, ip, 554, 'admin', '',
                     rtsp, 1, is_online,
                     datetime.now().isoformat() if is_online else None,
                     zone_type)
                )
                camera_ids.append(cid)
                store_camera_map[code].append(cid)

        # ── Staff ──────────────────────────────────────────────────────────
        staff_ids: list[str] = []
        kmf_codes = list(store_ids.keys())[:4]   # KMF stores
        mgbt_codes = list(store_ids.keys())[4:]  # MGBT stores

        kmf_counter = 1
        mgbt_counter = 1
        depts = ['Sales', 'Sales', 'Sales', 'Billing', 'Floor Manager']
        designations = ['Sales Executive', 'Senior Sales Executive', 'Sales Associate', 'Cashier', 'Floor Manager']

        for code, sid in store_ids.items():
            is_kmf = code.startswith('KMF')
            names = KMF_NAMES if is_kmf else MGBT_NAMES
            count = 10 if is_kmf else 11

            for j in range(count):
                stid = _uid()
                name_idx = (kmf_counter + j - 1) % len(KMF_NAMES) if is_kmf else (mgbt_counter + j - 1) % len(MGBT_NAMES)
                name = names[name_idx]
                if is_kmf:
                    emp_code = f"KMF{kmf_counter:03d}"
                    kmf_counter += 1
                else:
                    emp_code = f"MGBT{mgbt_counter:03d}"
                    mgbt_counter += 1
                dept_idx = j % len(depts)
                await db.execute(
                    """INSERT INTO staff (id, name, employee_code, store_id, department, designation, is_active)
                       VALUES (?,?,?,?,?,?,?)""",
                    (stid, name, emp_code, sid, depts[dept_idx], designations[dept_idx], 1)
                )
                staff_ids.append(stid)

                # Daily metrics for today
                metric_id = _uid()
                compliance = round(random.uniform(70, 98), 1)
                await db.execute(
                    """INSERT OR IGNORE INTO staff_daily_metrics
                       (id, staff_id, date, compliance_score, uniform_compliance, phone_violations, idle_minutes, counter_presence, customers_attended)
                       VALUES (?,?,?,?,?,?,?,?,?)""",
                    (metric_id, stid, today, compliance,
                     round(random.uniform(80, 100), 1),
                     random.randint(0, 4),
                     random.randint(10, 60),
                     round(random.uniform(75, 100), 1),
                     random.randint(5, 40))
                )

        # ── Alerts ────────────────────────────────────────────────────────
        unack_count = 0
        all_store_codes = list(store_ids.keys())
        for i in range(18):
            aid = _uid()
            store_code = random.choice(all_store_codes)
            sid = store_ids[store_code]
            cam_list = store_camera_map[store_code]
            cam_id = random.choice(cam_list) if cam_list else None
            atype, severity, title, desc = random.choice(ALERT_TEMPLATES)
            is_ack = 0 if unack_count < 5 else 1
            if not is_ack:
                unack_count += 1
            mins_ago = random.randint(5, 480)
            ts = (now_dt - timedelta(minutes=mins_ago)).isoformat()
            await db.execute(
                """INSERT INTO alerts (id, store_id, camera_id, type, severity, title, description,
                   timestamp, is_acknowledged, acknowledged_by)
                   VALUES (?,?,?,?,?,?,?,?,?,?)""",
                (aid, sid, cam_id, atype, severity, title, desc, ts, is_ack,
                 'Admin' if is_ack else None)
            )

        # ── Footfall hourly ───────────────────────────────────────────────
        current_hour = now_dt.hour
        for code, sid in store_ids.items():
            for h in range(10, min(current_hour + 1, 22)):
                fid = _uid()
                entries = _footfall_for_hour(h)
                exits = int(entries * random.uniform(0.7, 0.95))
                await db.execute(
                    """INSERT OR IGNORE INTO footfall_hourly (id, store_id, date, hour, entries, exits)
                       VALUES (?,?,?,?,?,?)""",
                    (fid, sid, today, h, entries, exits)
                )

        # ── Heatmap (Ameerpet store, current hour) ─────────────────────
        amp_sid = store_ids['KMF-AMP']
        heatmap_values = {
            'Entrance': random.randint(80, 100),
            'Sarees': random.randint(60, 80),
            'Kurtis': random.randint(50, 70),
            "Men's": random.randint(40, 60),
            'Kids': random.randint(30, 50),
            'Accessories': random.randint(15, 30),
            'Billing': random.randint(60, 75),
            'Trial Rooms': random.randint(30, 50),
        }
        for zone_name, row, col in HEATMAP_ZONES:
            hid = _uid()
            val = heatmap_values.get(zone_name, 20)
            await db.execute(
                """INSERT OR IGNORE INTO heatmap_data
                   (id, store_id, date, hour, zone_name, zone_row, zone_col, person_count, avg_dwell_seconds)
                   VALUES (?,?,?,?,?,?,?,?,?)""",
                (hid, amp_sid, today, current_hour, zone_name, row, col, val, random.uniform(60, 300))
            )

        # ── Store daily summary (today + last 7 days) ─────────────────
        for code, sid in store_ids.items():
            for days_back in range(8):
                day = (date.today() - timedelta(days=days_back)).isoformat()
                footfall = random.randint(150, 250)
                bills = random.randint(35, 70)
                conversion = round(bills / footfall * 100, 1)
                revenue = round(random.uniform(150000, 400000), 2)
                compliance = round(random.uniform(75, 95), 1)
                alerts_cnt = random.randint(2, 12)
                dsid = _uid()
                await db.execute(
                    """INSERT OR IGNORE INTO store_daily_summary
                       (id, store_id, date, total_footfall, total_bills, conversion_rate, revenue, avg_compliance_score, total_alerts)
                       VALUES (?,?,?,?,?,?,?,?,?)""",
                    (dsid, sid, day, footfall, bills, conversion, revenue, compliance, alerts_cnt)
                )

        await db.commit()
