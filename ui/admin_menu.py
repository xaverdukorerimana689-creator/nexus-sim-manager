"""The three-dot admin dropdown menu."""
from kivy.uix.popup import Popup
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.metrics import dp
from core.theme import c


MENU_ITEMS = [
    ("Admin Dashboard",           "admin_dashboard"),
    ("Customer Management",       "customer_records"),
    ("Registration Management",   "registration_review"),
    ("Pending Registrations",     "registration_review"),
    ("Approved Registrations",    "customer_records"),
    ("Rejected Registrations",    "customer_records"),
    ("Administrator Accounts",    "admin_accounts"),
    ("Change Password",           "change_password"),
    ("Activity Logs",             "activity_logs"),
    ("Reports & Statistics",      "reports"),
    ("Database Backup",           "SETTINGS"),
    ("Database Restore",          "SETTINGS"),
    ("Application Settings",      "settings"),
    ("Privacy & Security",        "privacy_security"),
    ("Clear Demonstration Data",  "CLEAR_DATA"),
    ("About Application",         "about"),
    ("Logout",                    "LOGOUT"),
]


class AdminMenuPopup(Popup):
    def __init__(self, **kw):
        super().__init__(
            title='Administrator Menu',
            size_hint=(0.9, 0.9),
            title_color=c('white'),
            separator_color=c('blue'),
            **kw
        )
        box = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(4))
        sv = ScrollView()
        items = BoxLayout(orientation='vertical', spacing=dp(4),
                          size_hint_y=None)
        items.bind(minimum_height=items.setter('height'))

        for label, action in MENU_ITEMS:
            btn = Button(text=label, size_hint_y=None, height=dp(46),
                         background_normal='',
                         background_color=c('card_bg'),
                         color=c('white'), halign='left')
            btn.bind(on_press=lambda b, act=action: self._handle(act))
            items.add_widget(btn)

        sv.add_widget(items)
        box.add_widget(sv)
        self.content = box

    def _handle(self, action):
        app = self._app()
        self.dismiss()

        if action == "LOGOUT":
            app.auth.logout()
            app.root.current = 'welcome'
            return

        if action == "CLEAR_DATA":
            from ui.widgets import confirm_dialog
            def do():
                s = app.auth.current_session()
                if not s:
                    app.root.current = 'admin_login'
                    return
                app.db.clear_all_demo_data(actor=s['username'])
            confirm_dialog(
                'Clear Demo Data',
                'This will delete ALL demonstration customers and '
                'registrations. Continue?', do)
            return

        if action == "SETTINGS":
            app.root.current = 'settings'
            return

        if not app.auth.is_admin_authenticated():
            app.root.current = 'admin_login'
            return
        app.root.current = action

    def _app(self):
        from kivy.app import App
        return App.get_running_app()
