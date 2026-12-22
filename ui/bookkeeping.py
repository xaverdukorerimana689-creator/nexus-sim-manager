from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.metrics import dp
from core.theme import c
from ui.base import BaseScreen
from ui.widgets import input_field, primary_button, ghost_button, title_label, card

class BookkeepingScreen(BaseScreen):
    def __init__(self, **kw):
        super().__init__(**kw)
        outer = BoxLayout(orientation='vertical', padding=dp(12), spacing=dp(8))
        outer.add_widget(title_label('Agent Bookkeeping (Creditors / Debtors)', 16))
        self.totals_row = GridLayout(cols=2, spacing=dp(8), size_hint_y=None, height=dp(160))
        outer.add_widget(self.totals_row)
        self.name_in = input_field('Customer Name')
        self.phone_in = input_field('Phone Number')
        self.amt_in = input_field('Amount (RWF)')
        self.desc_in = input_field('Description / Note')
        for f in (self.name_in, self.phone_in, self.amt_in, self.desc_in):
            outer.add_widget(f)
        btn_row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        self.type = 'DEBTOR'
        self.debtor_btn = Button(text='Debtor (Owed to me)', background_normal='',
                                 background_color=c('blue'), color=c('white'), bold=True)
        self.creditor_btn = Button(text='Creditor (I owe)', background_normal='',
                                   background_color=c('sky'), color=c('white'), bold=True)
        self.debtor_btn.bind(on_press=lambda *a: self._set_type('DEBTOR'))
        self.creditor_btn.bind(on_press=lambda *a: self._set_type('CREDITOR'))
        btn_row.add_widget(self.debtor_btn)
        btn_row.add_widget(self.creditor_btn)
        outer.add_widget(btn_row)
        outer.add_widget(primary_button('Add Entry', self._add_entry))
        self.list_box = GridLayout(cols=1, spacing=dp(6), size_hint_y=None)
        self.list_box.bind(minimum_height=self.list_box.setter('height'))
        sv = ScrollView()
        sv.add_widget(self.list_box)
        outer.add_widget(sv)
        outer.add_widget(ghost_button('Back',
                       lambda *a: setattr(self.manager, 'current', 'admin_dashboard')))
        self.add_widget(outer)

    def on_pre_enter(self):
        self._refresh()

    def _set_type(self, t):
        self.type = t
        self.debtor_btn.background_color = c('blue') if t == 'DEBTOR' else c('sky')
        self.creditor_btn.background_color = c('blue') if t == 'CREDITOR' else c('sky')

    def _refresh(self):
        self.totals_row.clear_widgets()
        t = self.app.db.bookkeeping_totals()
        for label, val, col in [
            ('Debtors (Unpaid)', t['debtor_unpaid'], 'danger'),
            ('Creditors (Unpaid)', t['creditor_unpaid'], 'warning'),
            ('Debtors (Paid)', t['debtor_paid'], 'success'),
            ('Creditors (Paid)', t['creditor_paid'], 'success'),
        ]:
            b = card()
            b.add_widget(Label(text=f"{val:,.0f} RWF", font_size=dp(16), bold=True, color=c(col)))
            b.add_widget(Label(text=label, font_size=dp(11), color=c('grey')))
            self.totals_row.add_widget(b)
        self.list_box.clear_widgets()
        rows = self.app.db.list_bookkeeping()
        if not rows:
            self.list_box.add_widget(Label(text='No bookkeeping entries yet', color=c('grey')))
            return
        for r in rows:
            b = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(96), padding=dp(8), spacing=dp(3))
            color = 'danger' if r['entry_type'] == 'DEBTOR' else 'warning'
            b.add_widget(Label(text=f"{r['customer_name']} · {r['phone']}",
                               color=c('text_dark'), bold=True, font_size=dp(13)))
            b.add_widget(Label(text=f"{r['entry_type']}: {r['amount']:,.0f} RWF · {r['status']}",
                               color=c(color), font_size=dp(12)))
            b.add_widget(Label(text=r['description'] or '—', color=c('grey'), font_size=dp(11)))
            if r['status'] == 'UNPAID':
                b.add_widget(Button(text='Mark Paid', size_hint_y=None, height=dp(32),
                                    background_normal='', background_color=c('success'), color=c('white'),
                                    on_press=lambda *a, bid=r['id']: self._settle(bid)))
            self.list_box.add_widget(b)

    def _add_entry(self, *a):
        n = self.name_in.text.strip()
        p = self.phone_in.text.strip()
        amt = self.amt_in.text.strip()
        d = self.desc_in.text.strip()
        if not all([n, p, amt]):
            return
        try:
            amt_f = float(amt)
        except ValueError:
            return
        self.app.db.add_bookkeeping_entry(n, p, self.type, amt_f, d, 'admin')
        self.name_in.text = self.phone_in.text = self.amt_in.text = self.desc_in.text = ''
        self._refresh()

    def _settle(self, bid):
        self.app.db.settle_bookkeeping_entry(bid, 'admin')
        self._refresh()
