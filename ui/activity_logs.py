from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.metrics import dp
from core.theme import c
from ui.base import BaseScreen
from ui.widgets import ghost_button, title_label


class ActivityLogsScreen(BaseScreen):
    def __init__(self, **kw):
        super().__init__(**kw)
        outer = BoxLayout(orientation='vertical', padding=dp(12), spacing=dp(8))
        outer.add_widget(title_label('Activity Logs', 18))

        self.list = GridLayout(cols=1, spacing=dp(4), size_hint_y=None)
        self.list.bind(minimum_height=self.list.setter('height'))
        sv = ScrollView()
        sv.add_widget(self.list)
        outer.add_widget(sv)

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
        self.list.clear_widgets()
        for lg in self.app.db.get_audit_logs(limit=200):
            self.list.add_widget(Label(
                text=f"[{lg['created_at'][:19]}] {lg['actor']} · "
                     f"{lg['action']} · {lg['details'] or ''}",
                color=c('off_white'), font_size=dp(11),
                size_hint_y=None, height=dp(22), halign='left'))
