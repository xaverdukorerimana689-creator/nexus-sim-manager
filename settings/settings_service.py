class SettingsService:
    def __init__(self, db):
        self.db = db
        self.db.set_setting('theme', self.db.get_setting('theme', 'dark'))
        self.db.set_setting('session_timeout',
                            self.db.get_setting('session_timeout', '15'))

    def get(self, key, default=None):
        return self.db.get_setting(key, default)

    def set(self, key, value):
        self.db.set_setting(key, value)

    def toggle_theme(self):
        cur = self.get('theme', 'dark')
        new = 'light' if cur == 'dark' else 'dark'
        self.set('theme', new)
        return new
