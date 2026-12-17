from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.metrics import dp
from core.theme import c
from ui.base import BaseScreen
from ui.widgets import ghost_button, title_label


class PrivacySecurityScreen(BaseScreen):
    def __init__(self, **kw):
        super().__init__(**kw)
        outer = BoxLayout(orientation='vertical', padding=dp(16), spacing=dp(8))
        outer.add_widget(title_label('Privacy & Security', 20))

        text = (
            "NEXUS SIM Registration Manager is an educational demonstration.\n\n"
            "• All data is synthetic and stored locally (SQLite).\n"
            "• No real SIM registration is performed.\n"
            "• No connection to any telecom operator.\n"
            "• No PII is transmitted off-device.\n"
            "• Administrator passwords are salted and hashed with PBKDF2.\n"
            "• Sessions expire automatically after inactivity.\n"
            "• Actions are logged for audit.\n"
        )
        sv = ScrollView()
        lbl = Label(text=text, color=c('off_white'), font_size=dp(13),
                    halign='left', valign='top', size_hint_y=None)
        lbl.bind(width=lambda *a: setattr(lbl, 'text_size',
                                          (lbl.width - dp(20), None)))
        lbl.bind(texture_size=lambda *a: setattr(lbl, 'height',
                                                 lbl.texture_size[1]))
        sv.add_widget(lbl)
        outer.add_widget(sv)

        outer.add_widget(ghost_button('Back',
                       lambda *a: setattr(self.manager, 'current',
                                          'admin_dashboard')))
        self.add_widget(outer)
