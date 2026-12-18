from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.popup import Popup
from kivy.metrics import dp
from core.theme import c
from ui.base import BaseScreen
from ui.widgets import primary_button, ghost_button, input_field, confirm_dialog


class CustomerRecordsScreen(BaseScreen):
    def __init__(self, **kw):
        super().__init__(**kw)
        outer = BoxLayout(orientation='vertical', padding=dp(12), spacing=dp(8))

        outer.add_widget(Label(text='Customer Records', font_size=dp(20),
                               bold=True, color=c('text_dark'),
                               size_hint_y=None, height=dp(36)))

        search_row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        self.search = input_field('Search name, SIM, barcode or PUK')
        search_row.add_widget(self.search)
        search_row.add_widget(Button(text='Find', size_hint_x=None,
                                     width=dp(80), background_normal='',
                                     background_color=c('blue'),
                                     color=c('white'), on_press=self._load))
        outer.add_widget(search_row)

        self.filter = {'status': 'ALL'}
        frow = BoxLayout(size_hint_y=None, height=dp(36), spacing=dp(4))
        for st in ('ALL', 'PENDING', 'APPROVED', 'REJECTED'):
            frow.add_widget(Button(text=st, background_normal='',
                                   background_color=c('sky'),
                                   color=c('white'),
                                   on_press=lambda b, s=st: self._set_filter(s)))
        outer.add_widget(frow)

        self.list_box = GridLayout(cols=1, spacing=dp(6), size_hint_y=None)
        self.list_box.bind(minimum_height=self.list_box.setter('height'))
        sv = ScrollView()
        sv.add_widget(self.list_box)
        outer.add_widget(sv)

        outer.add_widget(ghost_button('Back',
                       lambda *a: setattr(self.manager, 'current', 'dashboard')))
        self.add_widget(outer)

    def on_pre_enter(self):
        self._load()

    def _set_filter(self, s):
        self.filter['status'] = s
        self._load()

    def _load(self, *a):
        self.list_box.clear_widgets()
        rows = self.app.db.list_customers(
            status_filter=self.filter['status'],
            search=self.search.text.strip() or None
        )
        if not rows:
            self.list_box.add_widget(Label(text='No records found',
                                           color=c('grey')))
            return
        for r in rows:
            self.list_box.add_widget(self._row(r))

    def _row(self, r):
        b = BoxLayout(orientation='vertical', size_hint_y=None,
                      height=dp(140), padding=dp(8), spacing=dp(3))
        b.add_widget(Label(text=f"{r['full_name']}   ·   {r['sim_number']}",
                           color=c('text_dark'), font_size=dp(14), bold=True,
                           halign='left'))
        b.add_widget(Label(
            text=f"Barcode: {r.get('sim_barcode') or '—'}   ·   PUK: {r.get('puk_number') or '—'}",
            color=c('grey'), font_size=dp(11), halign='left'))
        b.add_widget(Label(
            text=f"{r['country']} · DOB {r['date_of_birth']} · {r.get('gender') or '—'}",
            color=c('grey'), font_size=dp(11), halign='left'))
        status = r.get('status') or 'PENDING'
        scol = {'PENDING': 'warning', 'APPROVED': 'success',
                'REJECTED': 'danger'}.get(status, 'grey')
        b.add_widget(Label(text=f"Status: {status}", color=c(scol),
                           font_size=dp(12), halign='left'))
        btns = BoxLayout(size_hint_y=None, height=dp(34), spacing=dp(4))
        btns.add_widget(Button(text='Edit', background_normal='',
                               background_color=c('blue'), color=c('white'),
                               on_press=lambda *a, cid=r['id']: self._edit(cid)))
        btns.add_widget(Button(text='Delete', background_normal='',
                               background_color=c('danger'), color=c('white'),
                               on_press=lambda *a, cid=r['id']: self._delete(cid)))
        b.add_widget(btns)
        return b

    def _edit(self, cid):
        cust = self.app.db.get_customer(cid)
        if not cust:
            return
        box = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(5))
        u = input_field('Username');      u.text = cust.get('username') or ''
        n = input_field('Full name');     n.text = cust['full_name']
        s = input_field('Phone/SIM');     s.text = cust['sim_number']
        bc = input_field('Barcode');      bc.text = cust.get('sim_barcode') or ''
        puk = input_field('PUK');         puk.text = cust.get('puk_number') or ''
        d = input_field('DOB');           d.text = cust['date_of_birth']
        co = input_field('Country');      co.text = cust['country']
        em = input_field('Email');        em.text = cust.get('email') or ''
        for f in (u, n, s, bc, puk, d, co, em):
            box.add_widget(f)
        popup = Popup(title='Edit', content=box, size_hint=(0.9, 0.8),
                      title_color=c('white'))
        def save(*a):
            self.app.db.update_customer(
                cid, n.text.strip(), s.text.strip(), d.text.strip(),
                co.text.strip(), actor='demo-user',
                sim_barcode=bc.text.strip(), puk_number=puk.text.strip(),
                username=u.text.strip(), gender=cust.get('gender') or '',
                email=em.text.strip()
            )
            popup.dismiss()
            self._load()
        box.add_widget(primary_button('Save', save))
        popup.open()

    def _delete(self, cid):
        def do():
            self.app.db.delete_customer(cid, actor='demo-user')
            self._load()
        confirm_dialog('Delete', 'Delete this record permanently?', do)
