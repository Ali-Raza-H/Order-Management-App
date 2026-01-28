from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QLabel,
    QVBoxLayout,
)


class ChangeRoleDialog(QDialog):
    def __init__(self, users, roles):
        super().__init__()
        self.setWindowTitle("Manage Access Levels")

        layout = QVBoxLayout()
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        title = QLabel("Manage Access Levels")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Arial", 12, QFont.Bold))
        title.setObjectName("sectionTitle")
        layout.addWidget(title)

        self.user_combo = QComboBox()
        for user in users:
            label = f"{user['username']} ({user['role']})"
            self.user_combo.addItem(label, user)
        if not users:
            self.user_combo.addItem("No users found", None)
        layout.addWidget(self.user_combo)

        self.role_combo = QComboBox()
        for role_value, role_label in roles:
            self.role_combo.addItem(role_label, role_value)
        layout.addWidget(self.role_combo)

        self.buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        layout.addWidget(self.buttons)

        if not users:
            self.buttons.button(QDialogButtonBox.Ok).setEnabled(False)

        self.user_combo.currentIndexChanged.connect(self._sync_role_selection)
        self._sync_role_selection()

        self.setLayout(layout)

    def _sync_role_selection(self):
        user = self.user_combo.currentData()
        if not user:
            return
        role_value = user.get("role")
        for idx in range(self.role_combo.count()):
            if self.role_combo.itemData(idx) == role_value:
                self.role_combo.setCurrentIndex(idx)
                break

    def selected_change(self):
        user = self.user_combo.currentData()
        new_role = self.role_combo.currentData()
        return user, new_role
