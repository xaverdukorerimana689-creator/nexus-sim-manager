from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.metrics import dp
from core.theme import c
from ui.base import BaseScreen
from ui.widgets import input_field, primary_button, ghost_button


class ChangePasswordScreen(BaseScreen):
    def __init__(self, **kw):
        super().__init__(**kw)
        root = BoxLayout(orientation='vertical', padding=dp(20), spacing=dp(10))
        root.add_widget(Label(text='Change Administrator Password',
                              font_size=dp(20), bold=True,
                              color=c('white'),
                              size_hint_y=None, height=dp(44)))

        self.cur = input_field('Current password', password=True)
        self.new = input_field('New password', password=True)
        self.confirm = input_field('Confirm new password', password=True)

        self.show_btn = ghost_button('Show Passwords', self._toggle_show)
        self.strength = Label(text='Strength: —', color=c('grey'),
                              size_hint_y=None, height=dp(22))

        for w in (self.cur, self.new, self.strength,
                  self.confirm, self.show_btn):
            root.add_widget(w)

        self.new.bind(text=self._on_new_text)

        root.add_widget(primary_button('Change Password', self._change))
        root.add_widget(ghost_button('Back',
                       lambda *a: setattr(self.manager, 'current',
                                          'admin_dashboard')))

        self.msg = Label(text='', color=c('bright_blue'),
                         size_hint_y=None, height=dp(30))
        root.add_widget(self.msg)

        self.add_widget(root)

    def on_pre_enter(self):
        if not self.app.auth.is_admin_authenticated():
            self.manager.current = 'admin_login'

    def _toggle_show(self, *a):
        for f in (self.cur, self.new, self.confirm):
            f.password = not f.password
        self.show_btn.text = ('Hide Passwords' if not self.new.password
                              else 'Show Passwords')

    def _on_new_text(self, *a):
        p = self.new.text
        if len(p) < 6:
            self.strength.text = 'Strength: Too short'
            self.strength.color = c('danger')
        elif p.isdigit() or len(p) < 8:
            self.strength.text = 'Strength: Weak'
            self.strength.color = c('warning')
        elif (any(ch.isdigit() for ch in p)
              and any(ch.isalpha() for ch in p) and len(p) >= 8):
            self.strength.text = 'Strength: Strong'
            self.strength.color = c('success')
        else:
            self.strength.text = 'Strength: Medium'
            self.strength.color = c('bright_blue')

    def _change(self, *a):
        ok, msg = self.app.auth.change_password(
            self.cur.text, self.new.text, self.confirm.text)
        self.msg.text = msg
        self.msg.color = c('success') if ok else c('danger')
        if ok:
            self.cur.text = self.new.text = self.confirm.text = ''
