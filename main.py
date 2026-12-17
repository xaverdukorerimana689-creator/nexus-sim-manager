"""NEXUS SIM Registration Manager — main entry point."""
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


class NexusApp(App):
    title = "NEXUS SIM Registration Manager"

    def build(self):
        Window.clearcolor = get_color_from_hex('#0A1F44')

        self.db = DatabaseManager()
        self.db.initialize()

        self.auth = AuthManager(self.db)
        self.auth.initialize_default_admin()

        self.settings = SettingsService(self.db)

        self.sm = ScreenManager(transition=FadeTransition(duration=0.2))

        self.sm.add_widget(WelcomeScreen(name='welcome'))
        self.sm.add_widget(LoginScreen(name='login'))
        self.sm.add_widget(DashboardScreen(name='dashboard'))
        self.sm.add_widget(CustomerFormScreen(name='customer_form'))
        self.sm.add_widget(CustomerRecordsScreen(name='customer_records'))
        self.sm.add_widget(RegistrationReviewScreen(name='registration_review'))
        self.sm.add_widget(AdminLoginScreen(name='admin_login'))
        self.sm.add_widget(AdminDashboardScreen(name='admin_dashboard'))
        self.sm.add_widget(ChangePasswordScreen(name='change_password'))
        self.sm.add_widget(AdminAccountsScreen(name='admin_accounts'))
        self.sm.add_widget(ActivityLogsScreen(name='activity_logs'))
        self.sm.add_widget(ReportsScreen(name='reports'))
        self.sm.add_widget(SettingsScreen(name='settings'))
        self.sm.add_widget(PrivacySecurityScreen(name='privacy_security'))
        self.sm.add_widget(AboutScreen(name='about'))

        return self.sm


if __name__ == "__main__":
    NexusApp().run()
