from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.metrics import dp
from core.theme import c
from ui.base import BaseScreen
from ui.widgets import primary_button, ghost_button


class WelcomeScreen(BaseScreen):
    def __init__(self, **kw):
        super().__init__(**kw)
        root = BoxLayout(orientation='vertical', padding=dp(24), spacing=dp(14))

        root.add_widget(Label(text='', size_hint_y=0.08))

        root.add_widget(Label(
            text='NEXUS', font_size=dp(42), bold=True,
            color=c('white'), size_hint_y=None, height=dp(56)))
        root.add_widget(Label(
            text='SIM Registration Manager', font_size=dp(18),
            color=c('bright_blue'), size_hint_y=None, height=dp(30)))
        root.add_widget(Label(text='', size_hint_y=None, height=dp(20)))

        root.add_widget(Label(
            text='Educational demonstration application.\n'
                 'Not affiliated with any telecom operator.\n'
                 'All data is synthetic.',
            font_size=dp(12), color=c('grey'), halign='center',
            size_hint_y=None, height=dp(70)))

        root.add_widget(Label(text='', size_hint_y=0.1))

        root.add_widget(primary_button('Customer Login', self._go_login))
        root.add_widget(ghost_button('Customer Registration', self._go_register))
        root.add_widget(ghost_button('Administrator Login', self._go_admin))

        self.add_widget(root)

    def _go_login(self, *a):
        self.manager.current = 'login'

    def _go_register(self, *a):
        self.manager.current = 'customer_form'

    def _go_admin(self, *a):
        self.manager.current = 'admin_login'
