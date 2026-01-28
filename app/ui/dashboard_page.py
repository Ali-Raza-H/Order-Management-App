from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from app.ui.analytics_page import AnalyticsPage
from app.ui.customers_page import CustomersPage
from app.ui.orders_page import OrdersPage
from app.ui.products_page import ProductsPage
from app.ui.settings_page import SettingsPage
from app.ui.stock_page import StockPage
from app.utils.permissions import is_admin


class DashboardPage(QWidget):
    def __init__(self, on_logout=None):
        super().__init__()
        self.on_logout = on_logout
        self.user_context = None
        self.current_role = "staff"

        self.stacked_widget = QStackedWidget(self)

        main_layout = QVBoxLayout()
        main_layout.setAlignment(Qt.AlignCenter)
        main_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.setSpacing(12)

        header_row = QHBoxLayout()
        header_row.addStretch()
        self.user_label = QLabel("")
        self.user_label.setObjectName("statusLabel")
        header_row.addWidget(self.user_label)
        self.logout_button = QPushButton("Logout")
        self.logout_button.clicked.connect(self.handle_logout)
        header_row.addWidget(self.logout_button)
        main_layout.addLayout(header_row)

        title_label = QLabel("Order Management Dashboard")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFont(QFont("Arial", 16, QFont.Bold))
        title_label.setObjectName("dashboardTitle")
        main_layout.addWidget(title_label)

        self.orders_button = QPushButton("Orders")
        self.customers_button = QPushButton("Customers")
        self.products_button = QPushButton("Products")
        self.analytics_button = QPushButton("Analytics")
        self.stock_button = QPushButton("Stock")
        self.settings_button = QPushButton("Settings")

        self.orders_button.clicked.connect(self.show_orders)
        self.customers_button.clicked.connect(self.show_customers)
        self.products_button.clicked.connect(self.show_products)
        self.analytics_button.clicked.connect(self.show_analytics)
        self.stock_button.clicked.connect(self.show_stock)
        self.settings_button.clicked.connect(self.show_settings)

        button_layout = QGridLayout()
        button_layout.setHorizontalSpacing(10)
        button_layout.setVerticalSpacing(10)
        button_layout.addWidget(self.orders_button, 0, 0)
        button_layout.addWidget(self.customers_button, 0, 1)
        button_layout.addWidget(self.products_button, 0, 2)
        button_layout.addWidget(self.analytics_button, 1, 0)
        button_layout.addWidget(self.stock_button, 1, 1)
        button_layout.addWidget(self.settings_button, 1, 2)
        main_layout.addLayout(button_layout)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setWidget(self.stacked_widget)
        main_layout.addWidget(scroll_area)
        self.setLayout(main_layout)

        self.orders_view = OrdersPage()
        self.customers_view = CustomersPage()
        self.products_view = ProductsPage()
        self.analytics_view = AnalyticsPage()
        self.stock_view = StockPage()
        self.settings_view = SettingsPage()

        self.stacked_widget.addWidget(self.orders_view)
        self.stacked_widget.addWidget(self.customers_view)
        self.stacked_widget.addWidget(self.products_view)
        self.stacked_widget.addWidget(self.analytics_view)
        self.stacked_widget.addWidget(self.stock_view)
        self.stacked_widget.addWidget(self.settings_view)

        self.apply_role(self.current_role)

    def set_user_context(self, user):
        self.user_context = user
        role = user.get("role", "staff")
        self.current_role = role
        username = user.get("username", "")
        self.user_label.setText(f"{username} ({role.title()})")
        self.apply_role(role)

    def clear_user_context(self):
        self.user_context = None
        self.current_role = "staff"
        self.user_label.setText("")
        self.apply_role(self.current_role)

    def apply_role(self, role):
        admin = is_admin(role)
        self.settings_button.setEnabled(admin)
        self.products_view.set_role(role)
        self.settings_view.set_role(role)

    def handle_logout(self):
        if self.on_logout:
            self.on_logout()

    def show_orders(self):
        try:
            self.orders_view.load_lists()
            self.orders_view.refresh_orders()
        except Exception:
            pass
        self.stacked_widget.setCurrentIndex(0)

    def show_customers(self):
        try:
            self.customers_view.refresh_customers()
        except Exception:
            pass
        self.stacked_widget.setCurrentIndex(1)

    def show_products(self):
        try:
            self.products_view.refresh_products()
        except Exception:
            pass
        self.stacked_widget.setCurrentIndex(2)

    def show_analytics(self):
        try:
            self.analytics_view.refresh_analytics()
        except Exception:
            pass
        self.stacked_widget.setCurrentIndex(3)

    def show_stock(self):
        try:
            self.stock_view.refresh_stock()
        except Exception:
            pass
        self.stacked_widget.setCurrentIndex(4)

    def show_settings(self):
        if not is_admin(self.current_role):
            return
        self.stacked_widget.setCurrentIndex(5)
