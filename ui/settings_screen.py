from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.metrics import dp
from core.theme import c
from ui.base import BaseScreen
from ui.widgets import ghost_button, title_label, confirm_dialog


class SettingsScreen(BaseScreen):
    def __init__(self, **kw):
        super().__init__(**kw)
        outer = BoxLayout(orientation='vertical', padding=dp(16), spacing=dp(8))
        outer.add_widget(title_label('Settings', 20))

        self.theme_lbl = Label(text='', color=c('white'),
                               size_hint_y=None, height=dp(26))
        outer.add_widget(self.theme_lbl)
        outer.add_widget(Button(text='Toggle Theme',
                                size_hint_y=None, height=dp(44),
                                background_normal='',
                                background_color=c('blue'),
                                color=c('white'),
                                on_press=self._toggle_theme))

        outer.add_widget(Label(text='Database', color=c('bright_blue'),
                               size_hint_y=None, height=dp(24)))
        outer.add_widget(Button(text='Backup Database',
                                size_hint_y=None, height=dp(44),
                                background_normal='',
                                background_color=c('blue'),
                                color=c('white'),
                                on_press=self._backup))
        outer.add_widget(Button(text='Restore Latest Backup',
                                size_hint_y=None, height=dp(44),
                                background_normal='',
                                background_color=c('warning'),
                                color=c('white'),
                                on_press=self._restore))

        self.msg = Label(text='', color=c('bright_blue'),
                         size_hint_y=None, height=dp(40))
        outer.add_widget(self.msg)

        outer.add_widget(Label(text='', size_hint_y=0.1))
        outer.add_widget(ghost_button('Back',
                       lambda *a: setattr(self.manager, 'current',
                                          'admin_dashboard')))
        self.add_widget(outer)

    def on_pre_enter(self):
        if not self.app.auth.is_admin_authenticated():
            self.manager.current = 'admin_login'
            return
        self._refresh()

    def _refresh(self):
        self.theme_lbl.text = f"Theme: {self.app.settings.get('theme', 'dark')}"

    def _toggle_theme(self, *a):
        new = self.app.settings.toggle_theme()
        self._refresh()
        self.msg.text = f'Theme set to {new} (applies after restart)'

    def _backup(self, *a):
        import os
        try:
            from kivy.app import App
            base = App.get_running_app().user_data_dir
        except Exception:
            base = '/tmp'
        dest = os.path.join(base, "nexus_backup.sql")
        self.app.db.backup_to(dest)
        self.app.db.log_action('admin', 'DB_BACKUP', dest)
        self.msg.text = f'Backup saved to {dest}'

    def _restore(self, *a):
        import os
        try:
            from kivy.app import App
            base = App.get_running_app().user_data_dir
        except Exception:
            base = '/tmp'
        dest = os.path.join(base, "nexus_backup.sql")
        if not os.path.exists(dest):
            self.msg.text = 'No backup found'
            return
        def do():
            try:
                self.app.db.restore_from(dest)
                self.msg.text = 'Database restored'
            except Exception as e:
                self.msg.text = f'Restore failed: {e}'
        confirm_dialog('Restore DB', 'Restore from latest backup?', do)
