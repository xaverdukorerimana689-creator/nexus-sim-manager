from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.metrics import dp
from kivy.graphics import Color, RoundedRectangle
from core.theme import c
from ui.base import BaseScreen
from ui.widgets import card, ghost_button


class AdminDashboardScreen(BaseScreen):
    def __init__(self, **kw):
        super().__init__(**kw)
        outer = BoxLayout(orientation='vertical')

        # Blue header
        top = BoxLayout(size_hint_y=None, height=dp(66),
                        padding=[dp(16), dp(10)], spacing=dp(8))
        with top.canvas.before:
            Color(*c('blue'))
            t_rect = RoundedRectangle(pos=top.pos, size=top.size,
                                      radius=[0, 0, dp(24), dp(24)])
        def _t_upd(inst, val):
            t_rect.pos = inst.pos
            t_rect.size = inst.size
        top.bind(pos=_t_upd, size=_t_upd)

        title_box = BoxLayout(orientation='vertical')
        title_box.add_widget(Label(text='Admin', font_size=dp(18), bold=True,
                                   color=c('white'), halign='left'))
        title_box.add_widget(Label(text='User ID: admin · Status: Active',
                                   font_size=dp(10), color=c('light_blue'),
                                   halign='left'))
        top.add_widget(title_box)

        self.menu_btn = Button(text='⋮', font_size=dp(28), bold=True,
                               size_hint_x=None, width=dp(56),
                               background_normal='',
                               background_color=(0, 0, 0, 0),
                               color=c('white'))
        self.menu_btn.bind(on_press=self._open_admin_menu)
        top.add_widget(self.menu_btn)
        outer.add_widget(top)

        # White stats grid
        self.stats_row = GridLayout(cols=2, spacing=dp(10),
                                     size_hint_y=None, height=dp(190),
                                     padding=[dp(14), dp(12)])
        outer.add_widget(self.stats_row)

        outer.add_widget(Label(text='Recent Activity', font_size=dp(15),
                               bold=True, color=c('text_dark'),
                               size_hint_y=None, height=dp(28)))
        self.activity_box = GridLayout(cols=1, spacing=dp(4),
                                        size_hint_y=None,
                                        padding=[dp(14), 0])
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
            ('Total Clients', 'total', 'bright_blue'),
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
                color=c('text_dark'), font_size=dp(11),
                size_hint_y=None, height=dp(22), halign='left'))

    def _stat(self, label, value, color):
        b = card()
        b.add_widget(Label(text=str(value), font_size=dp(32), bold=True,
                           color=c(color)))
        b.add_widget(Label(text=label, font_size=dp(12),
                           color=c('grey')))
        return b

    def _open_admin_menu(self, *a):
        from ui.admin_menu import AdminMenuPopup
        AdminMenuPopup().open()

    def _logout(self, *a):
        self.app.auth.logout()
        self.manager.current = 'welcome'
