"""Password hashing, admin auth, sessions, RBAC."""
import hashlib
import secrets
from datetime import datetime, timedelta

SESSION_TIMEOUT_MINUTES = 15


class AuthManager:
    def __init__(self, db):
        self.db = db
        self._current_session = None

    @staticmethod
    def _hash_password(password, salt):
        return hashlib.pbkdf2_hmac(
            'sha256', password.encode('utf-8'),
            salt.encode('utf-8'), 120_000
        ).hex()

    @staticmethod
    def _new_salt():
        return secrets.token_hex(16)

    def initialize_default_admin(self):
        # Step 1: check existence in its own connection
        with self.db.connection() as conn:
            row = conn.execute(
                "SELECT id FROM administrators WHERE username='admin'"
            ).fetchone()
        if row:
            return

        # Step 2: insert in its own connection
        salt = self._new_salt()
        pw_hash = self._hash_password("2468", salt)
        with self.db.connection() as conn:
            conn.execute(
                "INSERT INTO administrators "
                "(username, password_hash, salt, must_change_password, created_at) "
                "VALUES (?,?,?,?,?)",
                ("admin", pw_hash, salt, 1, datetime.utcnow().isoformat())
            )

        # Step 3: log AFTER the connection is closed
        self.db.log_action("SYSTEM", "INIT_ADMIN", "default admin created")

    def admin_login(self, username, password):
        with self.db.connection() as conn:
            row = conn.execute(
                "SELECT * FROM administrators WHERE username=? AND is_active=1",
                (username,)
            ).fetchone()
        if not row:
            return False, "Invalid credentials"
        if self._hash_password(password, row['salt']) != row['password_hash']:
            self.db.log_action(username, "LOGIN_FAILED", "wrong password")
            return False, "Invalid credentials"

        token = secrets.token_hex(24)
        expires = datetime.utcnow() + timedelta(minutes=SESSION_TIMEOUT_MINUTES)
        with self.db.connection() as conn:
            conn.execute(
                "INSERT INTO admin_sessions "
                "(admin_id, token, created_at, expires_at, active) VALUES (?,?,?,?,1)",
                (row['id'], token,
                 datetime.utcnow().isoformat(), expires.isoformat())
            )
            conn.execute(
                "UPDATE administrators SET last_login=? WHERE id=?",
                (datetime.utcnow().isoformat(), row['id'])
            )
        self._current_session = {
            'token': token, 'admin_id': row['id'],
            'username': row['username'],
            'expires': expires,
            'must_change': bool(row['must_change_password']),
        }
        self.db.log_action(username, "LOGIN_SUCCESS", "")
        return True, self._current_session

    def logout(self):
        if self._current_session:
            token = self._current_session['token']
            username = self._current_session['username']
            self._current_session = None
            with self.db.connection() as conn:
                conn.execute(
                    "UPDATE admin_sessions SET active=0 WHERE token=?",
                    (token,)
                )
            self.db.log_action(username, "LOGOUT", "")

    def current_session(self):
        if not self._current_session:
            return None
        if datetime.utcnow() > self._current_session['expires']:
            self.logout()
            return None
        self._current_session['expires'] = (
            datetime.utcnow() + timedelta(minutes=SESSION_TIMEOUT_MINUTES)
        )
        return self._current_session

    def is_admin_authenticated(self):
        return self.current_session() is not None

    def require_admin(self):
        s = self.current_session()
        if not s:
            raise PermissionError("Administrator authentication required")
        return s

    def change_password(self, current_password, new_password, confirm_password):
        s = self.current_session()
        if not s:
            return False, "Not authenticated"
        if new_password != confirm_password:
            return False, "New password and confirmation do not match"
        ok, msg = self.validate_password_strength(new_password)
        if not ok:
            return False, msg

        with self.db.connection() as conn:
            row = conn.execute(
                "SELECT password_hash, salt FROM administrators WHERE id=?",
                (s['admin_id'],)
            ).fetchone()
        if self._hash_password(current_password, row['salt']) != row['password_hash']:
            return False, "Current password is incorrect"

        new_salt = self._new_salt()
        new_hash = self._hash_password(new_password, new_salt)
        with self.db.connection() as conn:
            conn.execute(
                "UPDATE administrators SET password_hash=?, salt=?, "
                "must_change_password=0 WHERE id=?",
                (new_hash, new_salt, s['admin_id'])
            )
            conn.execute(
                "UPDATE admin_sessions SET active=0 WHERE admin_id=? AND token<>?",
                (s['admin_id'], s['token'])
            )
        s['must_change'] = False
        self.db.log_action(s['username'], "PASSWORD_CHANGED", "")
        return True, "Password updated successfully"

    @staticmethod
    def validate_password_strength(password):
        if len(password) < 6:
            return False, "Password must be at least 6 characters"
        if password.isdigit():
            return False, "Password must contain letters"
        return True, "OK"

    def list_admins(self):
        with self.db.connection() as conn:
            rows = conn.execute(
                "SELECT id, username, is_active, must_change_password, "
                "created_at, last_login FROM administrators ORDER BY id"
            ).fetchall()
            return [dict(r) for r in rows]

    def create_admin(self, username, password):
        if not username or len(username) < 3:
            return False, "Username too short"
        ok, msg = self.validate_password_strength(password)
        if not ok:
            return False, msg
        salt = self._new_salt()
        pw_hash = self._hash_password(password, salt)
        try:
            with self.db.connection() as conn:
                conn.execute(
                    "INSERT INTO administrators "
                    "(username, password_hash, salt, must_change_password, created_at) "
                    "VALUES (?,?,?,?,?)",
                    (username, pw_hash, salt, 1, datetime.utcnow().isoformat())
                )
        except Exception as e:
            return False, f"Error: {e}"
        actor = (self._current_session['username']
                 if self._current_session else 'SYSTEM')
        self.db.log_action(actor, "CREATE_ADMIN", f"username={username}")
        return True, "Administrator created"

    def deactivate_admin(self, admin_id):
        if self._current_session and self._current_session['admin_id'] == admin_id:
            return False, "Cannot deactivate your own account"
        with self.db.connection() as conn:
            conn.execute(
                "UPDATE administrators SET is_active=0 WHERE id=?", (admin_id,)
            )
        return True, "Administrator deactivated"
