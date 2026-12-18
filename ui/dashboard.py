from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.metrics import dp
from core.theme import c
from ui.base import BaseScreen
from ui.widgets import card, primary_button, ghost_button, title_label


class DashboardScreen(BaseScreen):
    def __init__(self, **kw):
        super().__init__(**kw)
        outer = BoxLayout(orientation='vertical', padding=dp(12), spacing=dp(10))

        header = BoxLayout(size_hint_y=None, height=dp(52), spacing=dp(8))
        header.add_widget(Label(text='Customer Dashboard', font_size=dp(20),
                                bold=True, color=c('text_dark')))
        header.add_widget(Button(
            text='⋮ Admin', size_hint_x=None, width=dp(100),
            background_normal='', background_color=c('blue'),
            color=c('white'), bold=True,
            on_press=lambda *a: setattr(self.manager, 'current', 'admin_login')))
        outer.add_widget(header)

        self.stats_row = GridLayout(cols=2, spacing=dp(10),
                                     size_hint_y=None, height=dp(190))
        outer.add_widget(self.stats_row)

        outer.add_widget(title_label('Quick Actions', 15))
        outer.add_widget(primary_button('New Registration', self._new))
        outer.add_widget(ghost_button('View Records', self._records))
        outer.add_widget(ghost_button('Review Registrations', self._review))
        outer.add_widget(ghost_button('Logout', self._logout))

        outer.add_widget(Label(text='', size_hint_y=0.1))
        self.add_widget(outer)

    def on_pre_enter(self):
        self._refresh()

    def _refresh(self):
        self.stats_row.clear_widgets()
        s = self.app.db.stats()
        for label, key, col in [
            ('Total Clients', 'total', 'bright_blue'),
            ('Approved', 'approved', 'success'),
            ('Pending', 'pending', 'warning'),
            ('Rejected', 'rejected', 'danger'),
        ]:
            self.stats_row.add_widget(self._stat_card(label, s[key], col))

    def _stat_card(self, label, value, color):
        card_b = card()
        card_b.add_widget(Label(text=str(value), font_size=dp(32), bold=True,
                                color=c(color)))
        card_b.add_widget(Label(text=label, font_size=dp(12),
                                color=c('grey')))
        return card_b

    def _new(self, *a):
        self.manager.current = 'customer_form'

    def _records(self, *a):
        self.manager.current = 'customer_records'

    def _review(self, *a):
        self.manager.current = 'registration_review'

    def _logout(self, *a):
        self.manager.current = 'welcome'
