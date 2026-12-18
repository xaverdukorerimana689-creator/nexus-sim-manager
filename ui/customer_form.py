from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.metrics import dp
from kivy.graphics import Color, RoundedRectangle
from core.theme import c
from ui.base import BaseScreen
from ui.widgets import primary_button, ghost_button, input_field, title_label


class CustomerFormScreen(BaseScreen):
    def __init__(self, **kw):
        super().__init__(**kw)

        root = BoxLayout(orientation='vertical')

        # Blue top header banner
        header = BoxLayout(size_hint_y=None, height=dp(90),
                           padding=[dp(20), dp(18)], orientation='vertical')
        with header.canvas.before:
            Color(*c('blue'))
            h_rect = RoundedRectangle(pos=header.pos, size=header.size,
                                      radius=[0, 0, dp(28), dp(28)])
        def _h_upd(inst, val):
            h_rect.pos = inst.pos
            h_rect.size = inst.size
        header.bind(pos=_h_upd, size=_h_upd)
        header.add_widget(Label(text='Registration form', font_size=dp(22),
                                bold=True, color=c('white'), halign='left'))
        root.add_widget(header)

        # Scrollable form
        sv = ScrollView()
        form = BoxLayout(orientation='vertical', padding=dp(20),
                         spacing=dp(12), size_hint_y=None)
        form.bind(minimum_height=form.setter('height'))

        self.f_username = input_field('Username')
        self.f_name = input_field('Full name')
        self.f_country = input_field('Country')
        self.f_email = input_field('E-mail')
        self.f_phone = input_field('Phone number (test SIM)')
        self.f_barcode = input_field('SIM Barcode Number (e.g. 89049032000123456789)')
        self.f_puk = input_field('PUK Number (8 digits)')

        for f in (self.f_username, self.f_name, self.f_country,
                  self.f_email, self.f_phone, self.f_barcode, self.f_puk):
            form.add_widget(f)

        # Gender selector
        g_row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(10))
        g_row.add_widget(Label(text='Gender', color=c('text_dark'),
                               size_hint_x=0.4, bold=True))
        self.gender = 'Male'
        self.male_btn = self._gender_btn('Male', True)
        self.female_btn = self._gender_btn('Female', False)
        g_row.add_widget(self.male_btn)
        g_row.add_widget(self.female_btn)
        form.add_widget(g_row)

        # Date of birth
        dob_row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        dob_row.add_widget(Label(text='Date of birth', color=c('text_dark'),
                                 size_hint_x=0.4, bold=True))
        self.dob = input_field('YYYY-MM-DD')
        dob_row.add_widget(self.dob)
        form.add_widget(dob_row)

        form.add_widget(primary_button('Create account', self._submit))

        self.msg = Label(text='', color=c('bright_blue'),
                         size_hint_y=None, height=dp(28))
        form.add_widget(self.msg)

        form.add_widget(ghost_button('Back',
                       lambda *a: setattr(self.manager, 'current', 'dashboard')))

        sv.add_widget(form)
        root.add_widget(sv)
        self.add_widget(root)

    def _gender_btn(self, label, selected):
        btn = Button(text=label, size_hint_y=None, height=dp(38),
                     background_normal='',
                     background_color=c('blue') if selected else c('sky'),
                     color=c('white'), bold=True)
        btn.bind(on_press=lambda *a: self._set_gender(label))
        return btn

    def _set_gender(self, g):
        self.gender = g
        self.male_btn.background_color = c('blue') if g == 'Male' else c('sky')
        self.female_btn.background_color = c('blue') if g == 'Female' else c('sky')

    def _submit(self, *a):
        u = self.f_username.text.strip()
        n = self.f_name.text.strip()
        co = self.f_country.text.strip()
        em = self.f_email.text.strip()
        ph = self.f_phone.text.strip()
        bc = self.f_barcode.text.strip()
        puk = self.f_puk.text.strip()
        d = self.dob.text.strip()

        if not all([u, n, co, ph, bc, puk, d]):
            self.msg.text = 'All fields are required'
            self.msg.color = c('danger')
            return
        if not ph.isdigit() or len(ph) < 6:
            self.msg.text = 'Phone/SIM must be digits (min 6)'
            self.msg.color = c('danger')
            return
        if not bc.isdigit() or len(bc) < 10:
            self.msg.text = 'SIM barcode must be digits (min 10)'
            self.msg.color = c('danger')
            return
        if not puk.isdigit() or len(puk) != 8:
            self.msg.text = 'PUK must be exactly 8 digits'
            self.msg.color = c('danger')
            return

        try:
            self.app.db.add_customer_with_registration(
                n, ph, d, co, actor=n,
                sim_barcode=bc, puk_number=puk,
                username=u, gender=self.gender, email=em
            )
            self.msg.text = 'Account created — status PENDING'
            self.msg.color = c('success')
            for f in (self.f_username, self.f_name, self.f_country,
                      self.f_email, self.f_phone, self.f_barcode,
                      self.f_puk, self.dob):
                f.text = ''
        except Exception as e:
            self.msg.text = f'Duplicate SIM/Barcode or error: {e}'
            self.msg.color = c('danger')
