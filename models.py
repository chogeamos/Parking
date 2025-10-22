import sqlite3, os
from datetime import datetime, timezone
DB = os.path.join(os.path.dirname(__file__), 'kparking.db')

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS parking (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        plate TEXT UNIQUE,
        phone TEXT,
        amount REAL,
        expiry TEXT,
        status TEXT DEFAULT 'active'
    )''')
    conn.commit()
    conn.close()

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def create_parking(plate, amount, expiry_iso, phone):
    conn = get_db()
    c = conn.cursor()
    try:
        c.execute('INSERT OR REPLACE INTO parking (plate, phone, amount, expiry, status) VALUES (?,?,?,?,?)',
                  (plate, phone, amount, expiry_iso, 'active'))
        conn.commit()
    finally:
        conn.close()

def get_parking(plate):
    conn = get_db()
    c = conn.cursor()
    c.execute('SELECT plate, phone, amount, expiry, status FROM parking WHERE plate=?', (plate,))
    row = c.fetchone()
    conn.close()
    if not row: return None
    return {"plate": row['plate'], "phone": row['phone'], "amount": row['amount'], "expiry": row['expiry'], "status": row['status']}

def extend_parking(plate, hours=1, amount=50):
    p = get_parking(plate)
    if not p: return (None, None)
    expiry = datetime.fromisoformat(p['expiry'])
    new_expiry = expiry + timedelta(hours=hours)
    conn = get_db()
    c = conn.cursor()
    c.execute('UPDATE parking SET expiry=?, amount=amount+? WHERE plate=?', (new_expiry.isoformat(), amount, plate))
    conn.commit()
    conn.close()
    return (new_expiry.isoformat(), amount)

def list_parkings():
    conn = get_db()
    c = conn.cursor()
    c.execute('SELECT plate, phone, amount, expiry, status FROM parking ORDER BY expiry DESC LIMIT 200')
    rows = c.fetchall()
    conn.close()
    res = []
    for r in rows:
        res.append({"plate":r[0],"phone":r[1],"amount":r[2],"expiry":r[3],"status":r[4]})
    return res

def expire_parking_check():
    # mark expired where expiry < now
    conn = get_db()
    c = conn.cursor()
    now = datetime.now(timezone.utc).isoformat()
    c.execute('UPDATE parking SET status="expired" WHERE expiry < ?', (now,))
    cnt = conn.total_changes
    conn.commit()
    conn.close()
    return cnt
