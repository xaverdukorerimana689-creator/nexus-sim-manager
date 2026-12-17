from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.metrics import dp
from core.theme import c
from ui.base import BaseScreen
from ui.widgets import primary_button, ghost_button, input_field, title_label


class CustomerFormScreen(BaseScreen):
    def __init__(self, **kw):
        super().__init__(**kw)
        outer = BoxLayout(orientation='vertical', padding=dp(16), spacing=dp(10))

        outer.add_widget(title_label('New Demonstration Registration', 18))
        outer.add_widget(Label(
            text='Use fictional data only. Do not enter real IDs or SIM info.',
            font_size=dp(11), color=c('grey'),
            size_hint_y=None, height=dp(40)))

        self.f_name = input_field('Full demonstration name')
        self.f_sim = input_field('Test SIM number (e.g. 0000000001)')
        self.f_dob = input_field('Date of birth (YYYY-MM-DD)')
        self.f_country = input_field('Country')

        for f in (self.f_name, self.f_sim, self.f_dob, self.f_country):
            outer.add_widget(f)

        outer.add_widget(primary_button('Submit Demo Registration',
                                        self._submit))
        outer.add_widget(ghost_button('Cancel',
                       lambda *a: setattr(self.manager, 'current', 'dashboard')))

        self.msg = Label(text='', color=c('bright_blue'),
                         size_hint_y=None, height=dp(24))
        outer.add_widget(self.msg)

        self.add_widget(outer)

    def _submit(self, *a):
        n = self.f_name.text.strip()
        s = self.f_sim.text.strip()
        d = self.f_dob.text.strip()
        co = self.f_country.text.strip()

        if not all([n, s, d, co]):
            self.msg.text = 'All fields are required'
            self.msg.color = c('danger')
            return
        if not s.isdigit() or len(s) < 6:
            self.msg.text = 'SIM must be digits (min 6)'
            self.msg.color = c('danger')
            return

        try:
            self.app.db.add_customer_with_registration(n, s, d, co, actor=n)
            self.msg.text = 'Registration created (PENDING review)'
            self.msg.color = c('success')
            self.f_name.text = ''
            self.f_sim.text = ''
            self.f_dob.text = ''
            self.f_country.text = ''
        except Exception as e:
            self.msg.text = f'Duplicate SIM or error: {e}'
            self.msg.color = c('danger')
