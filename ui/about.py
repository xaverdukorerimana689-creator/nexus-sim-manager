from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.metrics import dp
from core.theme import c
from ui.base import BaseScreen
from ui.widgets import ghost_button, title_label


class AboutScreen(BaseScreen):
    def __init__(self, **kw):
        super().__init__(**kw)
        outer = BoxLayout(orientation='vertical', padding=dp(20), spacing=dp(8))
        outer.add_widget(title_label('About', 20))

        text = (
            "NEXUS SIM Registration Manager\n"
            "Version 1.0.0\n\n"
            "Educational demonstration project.\n"
            "Not affiliated with MTN, Airtel, or any telecom operator.\n"
            "All customer data is fictional.\n\n"
            "Built with Python, Kivy, SQLite.\n"
        )
        outer.add_widget(Label(text=text, color=c('off_white'),
                               font_size=dp(13), halign='center',
                               size_hint_y=None, height=dp(200)))

        outer.add_widget(Label(text='', size_hint_y=0.2))
        outer.add_widget(ghost_button('Back',
                       lambda *a: setattr(self.manager, 'current',
                                          'admin_dashboard')))
        self.add_widget(outer)
