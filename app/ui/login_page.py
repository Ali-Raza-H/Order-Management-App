from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import QLabel, QLineEdit, QPushButton, QScrollArea, QVBoxLayout, QWidget

from app.config import DEFAULT_ADMIN_PASSWORD, DEFAULT_ADMIN_USERNAME
from app.services import auth_service
from app.ui.components.dialogs import show_db_error
from app.ui.components.layouts import wrap_centered_card


class LoginPage(QWidget):
    def __init__(self, on_login=None):
        super().__init__()
        self.on_login = on_login

        content_layout = QVBoxLayout()
        content_layout.setSpacing(12)
        content_layout.setContentsMargins(0, 0, 0, 0)

        title_label = QLabel("Login")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFont(QFont("Arial", 16, QFont.Bold))
        title_label.setObjectName("sectionTitle")
        content_layout.addWidget(title_label)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")
        content_layout.addWidget(self.username_input)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.returnPressed.connect(self.handle_login)
        content_layout.addWidget(self.password_input)

        self.login_button = QPushButton("Login")
        self.login_button.clicked.connect(self.handle_login)
        content_layout.addWidget(self.login_button)

        self.status_label = QLabel("")
        self.status_label.setObjectName("statusLabel")
        content_layout.addWidget(self.status_label)

        hint_text = f"Default admin: {DEFAULT_ADMIN_USERNAME} / {DEFAULT_ADMIN_PASSWORD}"
        self.hint_label = QLabel(hint_text)
        self.hint_label.setObjectName("statusLabel")
        content_layout.addWidget(self.hint_label)

        wrapped = wrap_centered_card(content_layout, max_width=480, padding=22)
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setWidget(wrapped)

        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(scroll_area)
        self.setLayout(layout)

    def handle_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text()
        if not username or not password:
            self.status_label.setText("Enter a username and password.")
            return
        try:
            user = auth_service.verify_user(username, password)
        except Exception as exc:
            self.status_label.setText("Login failed due to a database error.")
            show_db_error(self, "Unable to verify user.", exc)
            return
        if not user:
            self.status_label.setText("Invalid username or password.")
            return
        self.status_label.setText("")
        self.password_input.clear()
        if self.on_login:
            self.on_login(user)

    def reset(self):
        self.username_input.clear()
        self.password_input.clear()
        self.status_label.setText("")
