from PyQt5.QtWidgets import QMessageBox


def show_error(parent, title, message):
    QMessageBox.critical(parent, title, message)


def show_db_error(parent, message, details=None):
    text = message
    if details:
        text = f"{message}\n\nDetails: {details}"
    QMessageBox.critical(parent, "Database Error", text)
