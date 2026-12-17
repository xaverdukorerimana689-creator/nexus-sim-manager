from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.metrics import dp
from core.theme import c
from ui.base import BaseScreen
from ui.widgets import primary_button, ghost_button, input_field


class LoginScreen(BaseScreen):
    """Simple customer-side identifier screen (not admin auth)."""
    def __init__(self, **kw):
        super().__init__(**kw)
        root = BoxLayout(orientation='vertical', padding=dp(24), spacing=dp(12))
        root.add_widget(Label(text='Customer Access', font_size=dp(24),
                              bold=True, color=c('white'),
                              size_hint_y=None, height=dp(50)))
        root.add_widget(Label(
            text='Enter a demo name to continue',
            font_size=dp(12), color=c('grey'),
            size_hint_y=None, height=dp(24)))

        self.name_input = input_field('Your demo name (e.g. Jane Doe)')
        root.add_widget(self.name_input)
        root.add_widget(primary_button('Continue', self._continue))
        root.add_widget(ghost_button('Back',
                       lambda *a: setattr(self.manager, 'current', 'welcome')))

        self.error = Label(text='', color=c('danger'),
                           size_hint_y=None, height=dp(20))
        root.add_widget(self.error)

        self.add_widget(root)

    def _continue(self, *a):
        name = self.name_input.text.strip()
        if not name:
            self.error.text = 'Please enter a name'
            return
        self.app.db.log_action(name, "CUSTOMER_LOGIN", "session started")
        self.manager.current = 'dashboard'
