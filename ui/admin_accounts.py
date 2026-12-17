from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.metrics import dp
from core.theme import c
from ui.base import BaseScreen
from ui.widgets import input_field, primary_button, ghost_button, title_label


class AdminAccountsScreen(BaseScreen):
    def __init__(self, **kw):
        super().__init__(**kw)
        outer = BoxLayout(orientation='vertical', padding=dp(12), spacing=dp(8))
        outer.add_widget(title_label('Administrator Accounts', 18))

        outer.add_widget(Label(text='Create New Administrator',
                               color=c('bright_blue'),
                               size_hint_y=None, height=dp(24)))
        self.new_user = input_field('New username')
        self.new_pass = input_field('Initial password', password=True)
        outer.add_widget(self.new_user)
        outer.add_widget(self.new_pass)
        outer.add_widget(primary_button('Create Administrator', self._create))
        self.msg = Label(text='', color=c('bright_blue'),
                         size_hint_y=None, height=dp(22))
        outer.add_widget(self.msg)

        self.list = GridLayout(cols=1, spacing=dp(4), size_hint_y=None)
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
        for a in self.app.auth.list_admins():
            state = 'Active' if a['is_active'] else 'Inactive'
            self.list.add_widget(Label(
                text=f"#{a['id']} {a['username']} · {state}",
                color=c('white'), size_hint_y=None, height=dp(24),
                halign='left'))

    def _create(self, *a):
        ok, msg = self.app.auth.create_admin(
            self.new_user.text.strip(), self.new_pass.text)
        self.msg.text = msg
        self.msg.color = c('success') if ok else c('danger')
        if ok:
            self.new_user.text = self.new_pass.text = ''
        self._load()
