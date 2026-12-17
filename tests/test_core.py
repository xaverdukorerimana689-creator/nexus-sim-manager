"""Basic test suite (runnable on Linux/Termux)."""
import sys, os, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from database.db_manager import DatabaseManager
from security.auth import AuthManager


def test_db_and_auth():
    db = DatabaseManager(db_path=tempfile.mktemp(suffix='.db'))
    db.initialize()
    auth = AuthManager(db)
    auth.initialize_default_admin()

    ok, _ = auth.admin_login("admin", "2468")
    assert ok, "Default admin login failed"

    ok, _ = auth.admin_login("admin", "wrong")
    assert not ok, "Wrong password accepted"

    ok, _ = auth.admin_login("admin", "2468")
    assert ok
    assert auth.is_admin_authenticated()

    ok, msg = auth.change_password("2468", "Newpass1", "Newpass1")
    assert ok, f"Change password failed: {msg}"

    auth.logout()
    ok, _ = auth.admin_login("admin", "2468")
    assert not ok, "Old password still works"
    ok, _ = auth.admin_login("admin", "Newpass1")
    assert ok, "New password rejected"

    db.add_customer_with_registration("Test User", "0000000001",
                                      "1990-01-01", "Ghana", "admin")
    stats = db.stats()
    assert stats['total'] == 1
    assert stats['pending'] == 1

    print("All tests passed.")


if __name__ == "__main__":
    test_db_and_auth()
