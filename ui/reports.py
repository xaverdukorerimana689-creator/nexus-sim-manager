from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.metrics import dp
from core.theme import c
from ui.base import BaseScreen
from ui.widgets import ghost_button, title_label


class ReportsScreen(BaseScreen):
    def __init__(self, **kw):
        super().__init__(**kw)
        outer = BoxLayout(orientation='vertical', padding=dp(16), spacing=dp(10))
        outer.add_widget(title_label('Reports & Statistics', 18))

        self.content = BoxLayout(orientation='vertical', spacing=dp(8))
        outer.add_widget(self.content)

        outer.add_widget(Button(text='Export CSV (demo data)',
                                size_hint_y=None, height=dp(44),
                                background_normal='',
                                background_color=c('blue'),
                                color=c('white'),
                                on_press=self._export))
        self.msg = Label(text='', color=c('bright_blue'),
                         size_hint_y=None, height=dp(24))
        outer.add_widget(self.msg)

        outer.add_widget(ghost_button('Back',
                       lambda *a: setattr(self.manager, 'current',
                                          'admin_dashboard')))
        self.add_widget(outer)

    def on_pre_enter(self):
        if not self.app.auth.is_admin_authenticated():
            self.manager.current = 'admin_login'
            return
        self._load()

    def _load(self):
        self.content.clear_widgets()
        s = self.app.db.stats()
        for k, v in s.items():
            self.content.add_widget(Label(
                text=f"{k.upper()}: {v}",
                color=c('white'), font_size=dp(14),
                size_hint_y=None, height=dp(28)))

    def _export(self, *a):
        import csv, os
        try:
            from kivy.app import App
            base = App.get_running_app().user_data_dir
        except Exception:
            base = '/tmp'
        path = os.path.join(base, "nexus_demo_report.csv")
        rows = self.app.db.list_customers()
        with open(path, 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f)
            w.writerow(['id', 'name', 'sim', 'dob', 'country', 'status'])
            for r in rows:
                w.writerow([r['id'], r['full_name'], r['sim_number'],
                            r['date_of_birth'], r['country'],
                            r.get('status')])
        self.msg.text = f'Exported to {path}'
