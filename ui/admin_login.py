from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.metrics import dp
from core.theme import c
from ui.base import BaseScreen
from ui.widgets import primary_button, ghost_button, input_field


class AdminLoginScreen(BaseScreen):
    def __init__(self, **kw):
        super().__init__(**kw)
        root = BoxLayout(orientation='vertical', padding=dp(24), spacing=dp(12))
        root.add_widget(Label(text='', size_hint_y=0.1))
        root.add_widget(Label(text='Administrator Login',
                              font_size=dp(24), bold=True,
                              color=c('white'),
                              size_hint_y=None, height=dp(44)))
        root.add_widget(Label(
            text='Authorized demonstration personnel only',
            font_size=dp(12), color=c('grey'),
            size_hint_y=None, height=dp(24)))

        self.user = input_field('Administrator username')
        self.pw = input_field('Password', password=True)
        root.add_widget(self.user)
        root.add_widget(self.pw)
        root.add_widget(primary_button('Sign In', self._login))
        root.add_widget(ghost_button('Back',
                       lambda *a: setattr(self.manager, 'current', 'welcome')))

        self.msg = Label(text='', color=c('danger'),
                         size_hint_y=None, height=dp(24))
        root.add_widget(self.msg)
        root.add_widget(Label(text='', size_hint_y=0.15))

        self.add_widget(root)

    def _login(self, *a):
        u = self.user.text.strip()
        p = self.pw.text
        ok, res = self.app.auth.admin_login(u, p)
        if not ok:
            self.msg.text = res
            return
        self.msg.text = ''
        self.user.text = self.pw.text = ''
        self.manager.current = 'admin_dashboard'
