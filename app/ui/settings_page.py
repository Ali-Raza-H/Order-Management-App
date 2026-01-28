from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (
    QDialog,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from app.data import init_db
from app.services import auth_service, export_service, user_management_service
from app.ui.dialogs.add_user_dialog import AddUserDialog
from app.ui.dialogs.change_role_dialog import ChangeRoleDialog
from app.ui.dialogs.delete_user_dialog import DeleteUserDialog
from app.ui.components.dialogs import show_db_error
from app.ui.components.layouts import ResponsiveLayoutManager, build_centered_container
from app.utils.constants import ROLE_ADMIN, ROLE_STAFF
from app.utils.permissions import is_admin


class SettingsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.current_role = "staff"
        self.breakpoint = 1300
        content_layout = QVBoxLayout()
        content_layout.setSpacing(16)
        content_layout.setContentsMargins(0, 0, 0, 0)

        title = QLabel("Settings")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setObjectName("sectionTitle")
        content_layout.addWidget(title)

        db_card = QFrame()
        db_card.setObjectName("card")
        db_layout = QVBoxLayout(db_card)
        db_layout.setContentsMargins(14, 14, 14, 14)
        db_layout.setSpacing(10)

        db_title = QLabel("Database & Defaults")
        db_title.setAlignment(Qt.AlignCenter)
        db_title.setFont(QFont("Arial", 14, QFont.Bold))
        db_title.setObjectName("sectionTitle")
        db_layout.addWidget(db_title)

        db_row = QHBoxLayout()
        self.create_db_button = QPushButton("Create Database")
        self.create_db_button.clicked.connect(self.handle_create_db)
        db_row.addWidget(self.create_db_button)

        self.insert_defaults_button = QPushButton("Insert Default Products")
        self.insert_defaults_button.clicked.connect(self.handle_insert_defaults)
        db_row.addWidget(self.insert_defaults_button)

        self.insert_admin_button = QPushButton("Insert Default Admin")
        self.insert_admin_button.clicked.connect(self.handle_insert_default_admin)
        db_row.addWidget(self.insert_admin_button)

        self.clear_db_button = QPushButton("Clear Database")
        self.clear_db_button.clicked.connect(self.handle_clear_db)
        db_row.addWidget(self.clear_db_button)
        db_layout.addLayout(db_row)

        self.settings_status = QLabel("")
        self.settings_status.setObjectName("statusLabel")
        db_layout.addWidget(self.settings_status)

        export_card = QFrame()
        export_card.setObjectName("card")
        export_layout = QVBoxLayout(export_card)
        export_layout.setContentsMargins(14, 14, 14, 14)
        export_layout.setSpacing(10)

        export_title = QLabel("Export & User Management")
        export_title.setAlignment(Qt.AlignCenter)
        export_title.setFont(QFont("Arial", 14, QFont.Bold))
        export_title.setObjectName("sectionTitle")
        export_layout.addWidget(export_title)

        export_label = QLabel("Export Data")
        export_layout.addWidget(export_label)
        export_row = QHBoxLayout()
        self.export_orders_button = QPushButton("Export Orders")
        self.export_orders_button.clicked.connect(self.handle_export_orders)
        export_row.addWidget(self.export_orders_button)

        self.export_customers_button = QPushButton("Export Customers")
        self.export_customers_button.clicked.connect(self.handle_export_customers)
        export_row.addWidget(self.export_customers_button)

        self.export_products_button = QPushButton("Export Products")
        self.export_products_button.clicked.connect(self.handle_export_products)
        export_row.addWidget(self.export_products_button)

        self.export_analytics_button = QPushButton("Export Analytics")
        self.export_analytics_button.clicked.connect(self.handle_export_analytics)
        export_row.addWidget(self.export_analytics_button)
        export_layout.addLayout(export_row)

        user_label = QLabel("User Management")
        export_layout.addWidget(user_label)
        user_grid = QGridLayout()
        user_grid.setHorizontalSpacing(10)
        user_grid.setVerticalSpacing(10)
        self.add_user_button = QPushButton("Add User")
        self.add_user_button.clicked.connect(self.handle_add_user)
        user_grid.addWidget(self.add_user_button, 0, 0)

        self.delete_user_button = QPushButton("Delete User")
        self.delete_user_button.clicked.connect(self.handle_delete_user)
        user_grid.addWidget(self.delete_user_button, 0, 1)

        self.add_admin_button = QPushButton("Add Admin")
        self.add_admin_button.clicked.connect(self.handle_add_admin)
        user_grid.addWidget(self.add_admin_button, 0, 2)

        self.delete_admin_button = QPushButton("Delete Admin")
        self.delete_admin_button.clicked.connect(self.handle_delete_admin)
        user_grid.addWidget(self.delete_admin_button, 1, 0)

        self.manage_roles_button = QPushButton("Manage Access Levels")
        self.manage_roles_button.clicked.connect(self.handle_manage_roles)
        user_grid.addWidget(self.manage_roles_button, 1, 1, 1, 2)
        export_layout.addLayout(user_grid)

        self.db_card = db_card
        self.export_card = export_card
        self.db_card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        self.export_card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)

        self.body_container = QWidget()
        self.body_layout = QVBoxLayout(self.body_container)
        self.body_layout.setContentsMargins(0, 0, 0, 0)
        self.body_layout.setSpacing(12)
        content_layout.addWidget(self.body_container)

        wrapped, self.page_card, page_inner = build_centered_container(max_width=1100, padding=18)
        page_inner.addLayout(content_layout)

        self.layout_manager = ResponsiveLayoutManager(
            self.breakpoint, self._apply_desktop_layout, self._apply_mobile_layout
        )

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setWidget(wrapped)

        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(scroll_area)
        self.setLayout(layout)
        self.layout_manager.update(self.width())

    def resizeEvent(self, event):
        self.layout_manager.update(self.width())
        super().resizeEvent(event)

    def _clear_body_layout(self):
        while self.body_layout.count():
            item = self.body_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.setParent(None)

    def _apply_desktop_layout(self):
        self._clear_body_layout()
        self.page_card.setMaximumWidth(1500)
        row = QHBoxLayout()
        row.setSpacing(12)
        row.addWidget(self.db_card, 1)
        row.addWidget(self.export_card, 1)
        self.body_layout.addLayout(row)

    def _apply_mobile_layout(self):
        self._clear_body_layout()
        self.page_card.setMaximumWidth(1100)
        self.body_layout.addWidget(self.db_card)
        self.body_layout.addWidget(self.export_card)

    def set_role(self, role):
        self.current_role = role
        admin = is_admin(role)
        self.create_db_button.setEnabled(admin)
        self.insert_defaults_button.setEnabled(admin)
        self.insert_admin_button.setEnabled(admin)
        self.clear_db_button.setEnabled(admin)
        self.export_orders_button.setEnabled(admin)
        self.export_customers_button.setEnabled(admin)
        self.export_products_button.setEnabled(admin)
        self.export_analytics_button.setEnabled(admin)
        self.add_user_button.setEnabled(admin)
        self.delete_user_button.setEnabled(admin)
        self.add_admin_button.setEnabled(admin)
        self.delete_admin_button.setEnabled(admin)
        self.manage_roles_button.setEnabled(admin)

    def handle_create_db(self):
        if not is_admin(self.current_role):
            self.settings_status.setText("Admin access required.")
            return
        try:
            init_db.create_database()
            self.settings_status.setText("Database ensured/created.")
        except Exception as exc:
            self.settings_status.setText("Error creating database.")
            show_db_error(self, "Could not create database.", exc)

    def handle_insert_defaults(self):
        if not is_admin(self.current_role):
            self.settings_status.setText("Admin access required.")
            return
        try:
            init_db.insert_default_products()
            self.settings_status.setText("Default products inserted.")
        except Exception as exc:
            self.settings_status.setText("Error inserting default products.")
            show_db_error(self, "Could not insert default products.", exc)

    def handle_insert_default_admin(self):
        if not is_admin(self.current_role):
            self.settings_status.setText("Admin access required.")
            return
        try:
            auth_service.ensure_default_admin()
            self.settings_status.setText("Default admin ensured.")
        except Exception as exc:
            self.settings_status.setText("Error inserting default admin.")
            show_db_error(self, "Could not insert default admin.", exc)

    def handle_clear_db(self):
        if not is_admin(self.current_role):
            self.settings_status.setText("Admin access required.")
            return
        reply = QMessageBox.question(
            self,
            "Confirm Clear",
            "This will clear orders, products, and customers. Continue?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply != QMessageBox.Yes:
            return
        try:
            init_db.clear_database()
            self.settings_status.setText("Database cleared.")
        except Exception as exc:
            self.settings_status.setText("Error clearing database.")
            show_db_error(self, "Could not clear database.", exc)

    def _select_export_path(self, title, default_path, file_filter):
        path, _ = QFileDialog.getSaveFileName(
            self, title, str(default_path), file_filter
        )
        if not path:
            return str(default_path), True
        return path, False

    def _show_success(self, title, message):
        QMessageBox.information(self, title, message)

    def _show_error(self, title, message):
        QMessageBox.critical(self, title, message)

    def handle_export_orders(self):
        if not is_admin(self.current_role):
            self._show_error("Export Orders", "Admin access required.")
            return
        default_path = export_service.default_export_path("orders", "csv")
        file_path, used_default = self._select_export_path(
            "Export Orders",
            default_path,
            "CSV Files (*.csv)",
        )
        try:
            saved_path = export_service.export_orders(file_path)
        except Exception as exc:
            self._show_error("Export Orders", f"Export failed: {exc}")
            return
        suffix = " (default folder)" if used_default else ""
        self._show_success(
            "Export Orders", f"Orders exported to:\n{saved_path}{suffix}"
        )

    def handle_export_customers(self):
        if not is_admin(self.current_role):
            self._show_error("Export Customers", "Admin access required.")
            return
        default_path = export_service.default_export_path("customers", "csv")
        file_path, used_default = self._select_export_path(
            "Export Customers",
            default_path,
            "CSV Files (*.csv)",
        )
        try:
            saved_path = export_service.export_customers(file_path)
        except Exception as exc:
            self._show_error("Export Customers", f"Export failed: {exc}")
            return
        suffix = " (default folder)" if used_default else ""
        self._show_success(
            "Export Customers", f"Customers exported to:\n{saved_path}{suffix}"
        )

    def handle_export_products(self):
        if not is_admin(self.current_role):
            self._show_error("Export Products", "Admin access required.")
            return
        default_path = export_service.default_export_path("products", "csv")
        file_path, used_default = self._select_export_path(
            "Export Products",
            default_path,
            "CSV Files (*.csv)",
        )
        try:
            saved_path = export_service.export_products(file_path)
        except Exception as exc:
            self._show_error("Export Products", f"Export failed: {exc}")
            return
        suffix = " (default folder)" if used_default else ""
        self._show_success(
            "Export Products", f"Products exported to:\n{saved_path}{suffix}"
        )

    def handle_export_analytics(self):
        if not is_admin(self.current_role):
            self._show_error("Export Analytics", "Admin access required.")
            return
        default_path = export_service.default_export_path("analytics", "csv")
        file_path, used_default = self._select_export_path(
            "Export Analytics",
            default_path,
            "CSV Files (*.csv)",
        )
        try:
            csv_path, json_path = export_service.export_analytics(file_path)
        except Exception as exc:
            self._show_error("Export Analytics", f"Export failed: {exc}")
            return
        suffix = " (default folder)" if used_default else ""
        self._show_success(
            "Export Analytics",
            f"Analytics exported to:\n{csv_path}\n{json_path}{suffix}",
        )

    def _open_add_user_dialog(self, role):
        role_label = "Admin" if role == ROLE_ADMIN else "User"
        dialog = AddUserDialog(f"Add {role_label}")
        if dialog.exec_() != QDialog.Accepted:
            return
        username, password, confirm_password = dialog.get_values()
        try:
            user_management_service.create_user(
                username, password, confirm_password, role
            )
        except ValueError as exc:
            self._show_error(f"Add {role_label}", str(exc))
            return
        except Exception as exc:
            self._show_error(f"Add {role_label}", f"Unable to add user: {exc}")
            return
        self._show_success(
            f"Add {role_label}", f"{role_label} created successfully."
        )

    def handle_add_user(self):
        if not is_admin(self.current_role):
            self._show_error("Add User", "Admin access required.")
            return
        self._open_add_user_dialog(ROLE_STAFF)

    def handle_add_admin(self):
        if not is_admin(self.current_role):
            self._show_error("Add Admin", "Admin access required.")
            return
        self._open_add_user_dialog(ROLE_ADMIN)

    def _open_delete_user_dialog(self, role):
        role_label = "Admin" if role == ROLE_ADMIN else "User"
        users = user_management_service.list_users(role)
        if not users:
            self._show_success(
                f"Delete {role_label}", f"No {role_label.lower()}s found."
            )
            return
        dialog = DeleteUserDialog(role_label, users)
        if dialog.exec_() != QDialog.Accepted:
            return
        selected = dialog.selected_user()
        if not selected:
            return
        confirm = QMessageBox.question(
            self,
            f"Delete {role_label}",
            f"Delete {selected['username']}?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if confirm != QMessageBox.Yes:
            return
        try:
            user_management_service.delete_user(selected["user_id"])
        except ValueError as exc:
            self._show_error(f"Delete {role_label}", str(exc))
            return
        except Exception as exc:
            self._show_error(f"Delete {role_label}", f"Unable to delete user: {exc}")
            return
        self._show_success(
            f"Delete {role_label}", f"{role_label} deleted successfully."
        )

    def handle_delete_user(self):
        if not is_admin(self.current_role):
            self._show_error("Delete User", "Admin access required.")
            return
        self._open_delete_user_dialog(ROLE_STAFF)

    def handle_delete_admin(self):
        if not is_admin(self.current_role):
            self._show_error("Delete Admin", "Admin access required.")
            return
        self._open_delete_user_dialog(ROLE_ADMIN)

    def handle_manage_roles(self):
        if not is_admin(self.current_role):
            self._show_error("Manage Access Levels", "Admin access required.")
            return
        users = user_management_service.list_users()
        if not users:
            self._show_success("Manage Access Levels", "No users found.")
            return
        roles = [(ROLE_ADMIN, "Admin"), (ROLE_STAFF, "Staff")]
        dialog = ChangeRoleDialog(users, roles)
        if dialog.exec_() != QDialog.Accepted:
            return
        selected_user, new_role = dialog.selected_change()
        if not selected_user or not new_role:
            return
        new_role_label = "Admin" if new_role == ROLE_ADMIN else "Staff"
        confirm = QMessageBox.question(
            self,
            "Manage Access Levels",
            f"Change role for {selected_user['username']} to {new_role_label}?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if confirm != QMessageBox.Yes:
            return
        try:
            updated = user_management_service.update_role(
                selected_user["user_id"], new_role
            )
        except ValueError as exc:
            self._show_error("Manage Access Levels", str(exc))
            return
        except Exception as exc:
            self._show_error(
                "Manage Access Levels", f"Unable to update role: {exc}"
            )
            return
        if not updated:
            self._show_success("Manage Access Levels", "Role unchanged.")
            return
        self._show_success(
            "Manage Access Levels",
            "Role updated. User may need to log in again for changes to apply.",
        )
