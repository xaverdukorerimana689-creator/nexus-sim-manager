from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.metrics import dp
from core.theme import c
from ui.base import BaseScreen
from ui.widgets import input_field, ghost_button


class RegistrationReviewScreen(BaseScreen):
    def __init__(self, **kw):
        super().__init__(**kw)
        outer = BoxLayout(orientation='vertical', padding=dp(12), spacing=dp(8))
        outer.add_widget(Label(text='Registration Review', font_size=dp(20),
                               bold=True, color=c('text_dark'),
                               size_hint_y=None, height=dp(36)))

        self.comment_input = input_field('Review comment (optional)')
        outer.add_widget(self.comment_input)

        self.list = GridLayout(cols=1, spacing=dp(6), size_hint_y=None)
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
        rows = self.app.db.list_customers(status_filter='PENDING')
        if not rows:
            self.list.add_widget(Label(text='No pending registrations',
                                       color=c('grey')))
            return
        for r in rows:
            self.list.add_widget(self._row(r))

    def _row(self, r):
        b = BoxLayout(orientation='vertical', size_hint_y=None,
                      height=dp(160), padding=dp(8), spacing=dp(4))
        b.add_widget(Label(text=f"{r['full_name']}  ·  {r['sim_number']}",
                           color=c('text_dark'), bold=True, font_size=dp(14)))
        b.add_widget(Label(
            text=f"Barcode: {r.get('sim_barcode') or '—'}",
            color=c('grey'), font_size=dp(11)))
        b.add_widget(Label(
            text=f"PUK: {r.get('puk_number') or '—'}",
            color=c('grey'), font_size=dp(11)))
        b.add_widget(Label(
            text=f"{r['country']} · DOB {r['date_of_birth']}",
            color=c('grey'), font_size=dp(11)))
        row = BoxLayout(size_hint_y=None, height=dp(36), spacing=dp(6))
        row.add_widget(Button(text='Approve', background_normal='',
                              background_color=c('success'),
                              color=c('white'),
                              on_press=lambda *a, rid=r['reg_id']:
                              self._decide(rid, 'APPROVED')))
        row.add_widget(Button(text='Reject', background_normal='',
                              background_color=c('danger'),
                              color=c('white'),
                              on_press=lambda *a, rid=r['reg_id']:
                              self._decide(rid, 'REJECTED')))
        b.add_widget(row)
        return b

    def _decide(self, reg_id, status):
        s = self.app.auth.require_admin()
        self.app.db.update_registration_status(
            reg_id, status, self.comment_input.text.strip(), s['username'])
        self._load()
