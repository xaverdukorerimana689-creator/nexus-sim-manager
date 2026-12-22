from kivy.config import Config
Config.set('graphics', 'width', '400')
Config.set('graphics', 'height', '750')
Config.set('kivy', 'exit_on_escape', '0')

from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, FadeTransition
from kivy.core.window import Window
from kivy.utils import get_color_from_hex

from database.db_manager import DatabaseManager
from security.auth import AuthManager
from settings.settings_service import SettingsService

from ui.welcome import WelcomeScreen
from ui.login import LoginScreen
from ui.dashboard import DashboardScreen
from ui.customer_form import CustomerFormScreen
from ui.customer_records import CustomerRecordsScreen
from ui.registration_review import RegistrationReviewScreen
from ui.admin_login import AdminLoginScreen
from ui.admin_dashboard import AdminDashboardScreen
from ui.change_password import ChangePasswordScreen
from ui.admin_accounts import AdminAccountsScreen
from ui.activity_logs import ActivityLogsScreen
from ui.reports import ReportsScreen
from ui.settings_screen import SettingsScreen
from ui.privacy_security import PrivacySecurityScreen
from ui.about import AboutScreen
from ui.bookkeeping import BookkeepingScreen

class NexusApp(App):
    title = "NEXUS SIM Registration & Bookkeeping"

    def build(self):
        Window.clearcolor = get_color_from_hex('#F2F7FD')
        self.db = DatabaseManager()
        self.db.initialize()
        self.auth = AuthManager(self.db)
        self.auth.initialize_default_admin()
        self.settings = SettingsService(self.db)
        self.sm = ScreenManager(transition=FadeTransition(duration=0.2))
        for screen_cls, name in [
            (WelcomeScreen, 'welcome'),
            (LoginScreen, 'login'),
            (DashboardScreen, 'dashboard'),
            (CustomerFormScreen, 'customer_form'),
            (CustomerRecordsScreen, 'customer_records'),
            (RegistrationReviewScreen, 'registration_review'),
            (AdminLoginScreen, 'admin_login'),
            (AdminDashboardScreen, 'admin_dashboard'),
            (ChangePasswordScreen, 'change_password'),
            (AdminAccountsScreen, 'admin_accounts'),
            (ActivityLogsScreen, 'activity_logs'),
            (ReportsScreen, 'reports'),
            (SettingsScreen, 'settings'),
            (PrivacySecurityScreen, 'privacy_security'),
            (AboutScreen, 'about'),
            (BookkeepingScreen, 'bookkeeping'),
        ]:
            self.sm.add_widget(screen_cls(name=name))
        return self.sm

if __name__ == "__main__":
    NexusApp().run()
