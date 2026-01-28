from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QLabel,
    QVBoxLayout,
)


class DeleteUserDialog(QDialog):
    def __init__(self, role_label, users):
        super().__init__()
        self.setWindowTitle(f"Delete {role_label}")

        layout = QVBoxLayout()
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        title = QLabel(f"Delete {role_label}")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Arial", 12, QFont.Bold))
        title.setObjectName("sectionTitle")
        layout.addWidget(title)

        self.user_combo = QComboBox()
        for user in users:
            label = f"{user['username']} (ID {user['user_id']})"
            self.user_combo.addItem(label, user)
        if not users:
            self.user_combo.addItem(f"No {role_label.lower()}s found", None)
        layout.addWidget(self.user_combo)

        self.buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        layout.addWidget(self.buttons)

        if not users:
            self.buttons.button(QDialogButtonBox.Ok).setEnabled(False)

        self.setLayout(layout)

    def selected_user(self):
        return self.user_combo.currentData()
