from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.metrics import dp
from core.theme import c
from ui.base import BaseScreen
from ui.widgets import card, ghost_button


class AdminDashboardScreen(BaseScreen):
    def __init__(self, **kw):
        super().__init__(**kw)
        outer = BoxLayout(orientation='vertical')

        top = BoxLayout(size_hint_y=None, height=dp(56), padding=[dp(12), 0],
                        spacing=dp(8))
        top.add_widget(Label(text='Administrator', font_size=dp(20),
                             bold=True, color=c('white')))
        self.menu_btn = Button(text='⋮', font_size=dp(28), bold=True,
                               size_hint_x=None, width=dp(56),
                               background_normal='',
                               background_color=c('blue'),
                               color=c('white'))
        self.menu_btn.bind(on_press=self._open_admin_menu)
        top.add_widget(self.menu_btn)
        outer.add_widget(top)

        self.stats_row = GridLayout(cols=2, spacing=dp(10),
                                     size_hint_y=None, height=dp(180),
                                     padding=[dp(12), 0])
        outer.add_widget(self.stats_row)

        outer.add_widget(Label(text='Recent Activity', font_size=dp(16),
                               bold=True, color=c('white'),
                               size_hint_y=None, height=dp(28)))
        self.activity_box = GridLayout(cols=1, spacing=dp(4),
                                        size_hint_y=None)
        self.activity_box.bind(minimum_height=self.activity_box.setter('height'))
        sv = ScrollView()
        sv.add_widget(self.activity_box)
        outer.add_widget(sv)

        outer.add_widget(ghost_button('Logout', self._logout))
        self.add_widget(outer)

    def on_pre_enter(self):
        if not self.app.auth.is_admin_authenticated():
            self.manager.current = 'admin_login'
            return
        self._refresh()

    def _refresh(self):
        self.stats_row.clear_widgets()
        s = self.app.db.stats()
        for label, key, color in [
            ('Total', 'total', 'blue'),
            ('Pending', 'pending', 'warning'),
            ('Approved', 'approved', 'success'),
            ('Rejected', 'rejected', 'danger'),
        ]:
            self.stats_row.add_widget(self._stat(label, s[key], color))

        self.activity_box.clear_widgets()
        logs = self.app.db.get_audit_logs(limit=8)
        for lg in logs:
            self.activity_box.add_widget(Label(
                text=f"[{lg['created_at'][:19]}] {lg['actor']} · {lg['action']}",
                color=c('off_white'), font_size=dp(11),
                size_hint_y=None, height=dp(22), halign='left'))

    def _stat(self, label, value, color):
        b = card()
        b.add_widget(Label(text=str(value), font_size=dp(30), bold=True,
                           color=c(color)))
        b.add_widget(Label(text=label, font_size=dp(12), color=c('grey')))
        return b

    def _open_admin_menu(self, *a):
        from ui.admin_menu import AdminMenuPopup
        AdminMenuPopup().open()

    def _logout(self, *a):
        self.app.auth.logout()
        self.manager.current = 'welcome'
