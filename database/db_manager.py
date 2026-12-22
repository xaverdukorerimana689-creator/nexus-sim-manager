import os
import sqlite3
import threading
from datetime import datetime
from contextlib import contextmanager

class DatabaseManager:
    def __init__(self, db_path=None):
        self._lock = threading.RLock()
        if db_path is None:
            try:
                from kivy.app import App
                user_dir = App.get_running_app().user_data_dir
            except Exception:
                user_dir = os.path.expanduser("~")
            self.db_path = os.path.join(user_dir, "nexus_sim.db")
        else:
            self.db_path = db_path

    @contextmanager
    def connection(self):
        with self._lock:
            conn = sqlite3.connect(self.db_path, check_same_thread=False, timeout=30.0)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON")
            try:
                yield conn
                conn.commit()
            except Exception:
                conn.rollback()
                raise
            finally:
                conn.close()

    def initialize(self):
        with self.connection() as conn:
            conn.executescript("""
            CREATE TABLE IF NOT EXISTS administrators (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                must_change_password INTEGER DEFAULT 0,
                is_active INTEGER DEFAULT 1,
                created_at TEXT NOT NULL,
                last_login TEXT
            );
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT DEFAULT '',
                full_name TEXT NOT NULL,
                sim_number TEXT UNIQUE NOT NULL,
                sim_barcode TEXT DEFAULT '',
                puk_number TEXT DEFAULT '',
                gender TEXT DEFAULT '',
                date_of_birth TEXT NOT NULL,
                country TEXT NOT NULL,
                email TEXT DEFAULT '',
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS registrations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'PENDING',
                review_comment TEXT,
                created_at TEXT NOT NULL,
                reviewed_at TEXT,
                reviewed_by TEXT,
                FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS bookkeeping (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                phone TEXT NOT NULL,
                entry_type TEXT NOT NULL,
                amount REAL NOT NULL,
                description TEXT DEFAULT '',
                status TEXT NOT NULL DEFAULT 'UNPAID',
                created_at TEXT NOT NULL,
                settled_at TEXT
            );
            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                actor TEXT NOT NULL,
                action TEXT NOT NULL,
                details TEXT,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS app_settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS admin_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                admin_id INTEGER NOT NULL,
                token TEXT UNIQUE NOT NULL,
                created_at TEXT NOT NULL,
                expires_at TEXT NOT NULL,
                active INTEGER DEFAULT 1,
                FOREIGN KEY (admin_id) REFERENCES administrators(id) ON DELETE CASCADE
            );
            """)

    def log_action(self, actor, action, details=""):
        with self.connection() as conn:
            conn.execute(
                "INSERT INTO audit_logs (actor, action, details, created_at) VALUES (?,?,?,?)",
                (actor, action, details, datetime.utcnow().isoformat())
            )

    def get_audit_logs(self, limit=100):
        with self.connection() as conn:
            rows = conn.execute(
                "SELECT actor, action, details, created_at FROM audit_logs ORDER BY id DESC LIMIT ?",
                (limit,)
            ).fetchall()
            return [dict(r) for r in rows]

    def add_customer_with_registration(self, full_name, sim_number, dob, country, actor,
                                       sim_barcode="", puk_number="", username="", gender="", email=""):
        now = datetime.utcnow().isoformat()
        with self.connection() as conn:
            cur = conn.execute(
                "INSERT INTO customers (username, full_name, sim_number, sim_barcode, puk_number, "
                "gender, date_of_birth, country, email, created_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
                (username, full_name, sim_number, sim_barcode, puk_number, gender, dob, country, email, now)
            )
            cid = cur.lastrowid
            conn.execute(
                "INSERT INTO registrations (customer_id, status, created_at) VALUES (?, 'PENDING', ?)",
                (cid, now)
            )
        self.log_action(actor, "CREATE_REGISTRATION", f"customer_id={cid}")
        return cid

    def list_customers(self, status_filter=None, search=None):
        sql = ("SELECT c.id, c.username, c.full_name, c.sim_number, c.sim_barcode, "
               "c.puk_number, c.gender, c.date_of_birth, c.country, c.email, "
               "c.created_at AS customer_created, r.id AS reg_id, r.status, "
               "r.review_comment, r.reviewed_at, r.reviewed_by "
               "FROM customers c LEFT JOIN registrations r ON r.customer_id = c.id ")
        params = []
        conds = []
        if status_filter and status_filter != 'ALL':
            conds.append("r.status = ?")
            params.append(status_filter)
        if search:
            conds.append("(c.full_name LIKE ? OR c.sim_number LIKE ? OR c.sim_barcode LIKE ? OR c.puk_number LIKE ?)")
            like = f"%{search}%"
            params.extend([like, like, like, like])
        if conds:
            sql += "WHERE " + " AND ".join(conds)
        sql += " ORDER BY c.created_at DESC"
        with self.connection() as conn:
            rows = conn.execute(sql, params).fetchall()
            return [dict(r) for r in rows]

    def get_customer(self, customer_id):
        with self.connection() as conn:
            row = conn.execute(
                "SELECT c.*, r.id AS reg_id, r.status, r.review_comment, r.reviewed_at, r.reviewed_by "
                "FROM customers c LEFT JOIN registrations r ON r.customer_id = c.id WHERE c.id = ?",
                (customer_id,)
            ).fetchone()
            return dict(row) if row else None

    def update_registration_status(self, reg_id, status, comment, reviewer):
        now = datetime.utcnow().isoformat()
        with self.connection() as conn:
            conn.execute(
                "UPDATE registrations SET status=?, review_comment=?, reviewed_at=?, reviewed_by=? WHERE id=?",
                (status, comment, now, reviewer, reg_id)
            )
        self.log_action(reviewer, f"SET_{status}", f"reg_id={reg_id}")

    def update_customer(self, customer_id, full_name, sim_number, dob, country, actor,
                        sim_barcode="", puk_number="", username="", gender="", email=""):
        with self.connection() as conn:
            conn.execute(
                "UPDATE customers SET username=?, full_name=?, sim_number=?, sim_barcode=?, "
                "puk_number=?, gender=?, date_of_birth=?, country=?, email=? WHERE id=?",
                (username, full_name, sim_number, sim_barcode, puk_number, gender, dob, country, email, customer_id)
            )
        self.log_action(actor, "UPDATE_CUSTOMER", f"id={customer_id}")

    def delete_customer(self, customer_id, actor):
        with self.connection() as conn:
            conn.execute("DELETE FROM customers WHERE id=?", (customer_id,))
        self.log_action(actor, "DELETE_CUSTOMER", f"id={customer_id}")

    def add_bookkeeping_entry(self, name, phone, entry_type, amount, description, actor):
        now = datetime.utcnow().isoformat()
        with self.connection() as conn:
            cur = conn.execute(
                "INSERT INTO bookkeeping (customer_name, phone, entry_type, amount, description, created_at) "
                "VALUES (?,?,?,?,?,?)",
                (name, phone, entry_type, float(amount), description, now)
            )
            bid = cur.lastrowid
        self.log_action(actor, "ADD_BOOKKEEPING", f"id={bid} {entry_type} {amount}")
        return bid

    def list_bookkeeping(self, entry_type=None):
        sql = "SELECT * FROM bookkeeping "
        params = []
        if entry_type and entry_type != 'ALL':
            sql += "WHERE entry_type = ? "
            params.append(entry_type)
        sql += "ORDER BY id DESC"
        with self.connection() as conn:
            rows = conn.execute(sql, params).fetchall()
            return [dict(r) for r in rows]

    def settle_bookkeeping_entry(self, entry_id, actor):
        now = datetime.utcnow().isoformat()
        with self.connection() as conn:
            conn.execute(
                "UPDATE bookkeeping SET status='PAID', settled_at=? WHERE id=?",
                (now, entry_id)
            )
        self.log_action(actor, "SETTLE_BOOKKEEPING", f"id={entry_id}")

    def bookkeeping_totals(self):
        with self.connection() as conn:
            credit = conn.execute(
                "SELECT COALESCE(SUM(amount),0) FROM bookkeeping WHERE entry_type='CREDITOR' AND status='UNPAID'"
            ).fetchone()[0]
            debit = conn.execute(
                "SELECT COALESCE(SUM(amount),0) FROM bookkeeping WHERE entry_type='DEBTOR' AND status='UNPAID'"
            ).fetchone()[0]
            credit_paid = conn.execute(
                "SELECT COALESCE(SUM(amount),0) FROM bookkeeping WHERE entry_type='CREDITOR' AND status='PAID'"
            ).fetchone()[0]
            debit_paid = conn.execute(
                "SELECT COALESCE(SUM(amount),0) FROM bookkeeping WHERE entry_type='DEBTOR' AND status='PAID'"
            ).fetchone()[0]
        return {'creditor_unpaid': credit, 'debtor_unpaid': debit,
                'creditor_paid': credit_paid, 'debtor_paid': debit_paid,
                'net_unpaid': debit - credit}

    def stats(self):
        with self.connection() as conn:
            total = conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
            pending = conn.execute("SELECT COUNT(*) FROM registrations WHERE status='PENDING'").fetchone()[0]
            approved = conn.execute("SELECT COUNT(*) FROM registrations WHERE status='APPROVED'").fetchone()[0]
            rejected = conn.execute("SELECT COUNT(*) FROM registrations WHERE status='REJECTED'").fetchone()[0]
        return {'total': total, 'pending': pending, 'approved': approved, 'rejected': rejected}

    def clear_all_demo_data(self, actor):
        with self.connection() as conn:
            conn.execute("DELETE FROM registrations")
            conn.execute("DELETE FROM customers")
            conn.execute("DELETE FROM bookkeeping")
        self.log_action(actor, "CLEAR_DEMO_DATA", "cleared all")

    def set_setting(self, key, value):
        with self.connection() as conn:
            conn.execute(
                "INSERT INTO app_settings (key, value) VALUES (?,?) "
                "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                (key, str(value))
            )

    def get_setting(self, key, default=None):
        with self.connection() as conn:
            row = conn.execute("SELECT value FROM app_settings WHERE key=?", (key,)).fetchone()
            return row['value'] if row else default

    def backup_to(self, dest_path):
        with self.connection() as conn:
            with open(dest_path, 'wb') as f:
                for line in conn.iterdump():
                    f.write((line + "\n").encode('utf-8'))

    def restore_from(self, src_path):
        with open(src_path, 'r', encoding='utf-8') as f:
            script = f.read()
        with self.connection() as conn:
            conn.executescript(script)
