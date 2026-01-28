from PyQt5.QtWidgets import QStackedWidget, QVBoxLayout, QWidget

from app.ui.dashboard_page import DashboardPage
from app.ui.login_page import LoginPage


class AppWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Order Management Dashboard")
        self.setGeometry(100, 100, 1000, 700)

        self.stacked_widget = QStackedWidget()
        self.login_view = LoginPage(on_login=self.handle_login)
        self.dashboard_view = DashboardPage(on_logout=self.handle_logout)

        self.stacked_widget.addWidget(self.login_view)
        self.stacked_widget.addWidget(self.dashboard_view)

        layout = QVBoxLayout()
        layout.addWidget(self.stacked_widget)
        self.setLayout(layout)

        self.stacked_widget.setCurrentIndex(0)

    def handle_login(self, user):
        self.dashboard_view.set_user_context(user)
        self.stacked_widget.setCurrentIndex(1)

    def handle_logout(self):
        self.dashboard_view.clear_user_context()
        self.login_view.reset()
        self.stacked_widget.setCurrentIndex(0)
