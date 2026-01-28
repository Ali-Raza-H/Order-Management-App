from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
    QHeaderView,
)

from app.data.repositories import customers_repo
from app.ui.components.dialogs import show_db_error
from app.ui.components.layouts import ResponsiveLayoutManager, build_centered_container
from app.utils.validators import is_valid_email, is_valid_phone


class CustomersPage(QWidget):
    def __init__(self):
        super().__init__()
        self.breakpoint = 1300
        content_layout = QVBoxLayout()
        content_layout.setSpacing(16)
        content_layout.setContentsMargins(0, 0, 0, 0)

        page_title = QLabel("Customers")
        page_title.setAlignment(Qt.AlignCenter)
        page_title.setFont(QFont("Arial", 16, QFont.Bold))
        page_title.setObjectName("sectionTitle")
        content_layout.addWidget(page_title)

        form_card = QFrame()
        form_card.setObjectName("card")
        form_layout = QVBoxLayout(form_card)
        form_layout.setContentsMargins(14, 14, 14, 14)
        form_layout.setSpacing(10)

        self.title_label = QLabel("Customer Details")
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setFont(QFont("Arial", 14, QFont.Bold))
        self.title_label.setObjectName("sectionTitle")
        form_layout.addWidget(self.title_label)

        self.first_name = QLineEdit()
        self.first_name.setPlaceholderText("First Name")
        form_layout.addWidget(self.first_name)

        self.surname = QLineEdit()
        self.surname.setPlaceholderText("Surname")
        form_layout.addWidget(self.surname)

        self.email = QLineEdit()
        self.email.setPlaceholderText("Email Address")
        form_layout.addWidget(self.email)

        self.phone = QLineEdit()
        self.phone.setPlaceholderText("Phone Number")
        form_layout.addWidget(self.phone)

        self.address = QTextEdit()
        self.address.setPlaceholderText("Address")
        form_layout.addWidget(self.address)

        self.status_label = QLabel("")
        self.status_label.setObjectName("statusLabel")
        form_layout.addWidget(self.status_label)

        self.submit_button = QPushButton("Add Customer")
        self.submit_button.clicked.connect(self.on_submit)
        self.update_button = QPushButton("Update Selected Customer")
        self.update_button.clicked.connect(self.on_update_customer)

        actions_row = QHBoxLayout()
        actions_row.addWidget(self.submit_button)
        actions_row.addWidget(self.update_button)
        form_layout.addLayout(actions_row)

        refresh_row = QHBoxLayout()
        self.customer_search = QLineEdit()
        self.customer_search.setPlaceholderText("Search customers...")
        self.customer_search.textChanged.connect(self.refresh_customers)
        refresh_row.addWidget(self.customer_search)

        self.refresh_button = QPushButton("Refresh Customers")
        self.refresh_button.clicked.connect(self.refresh_customers)
        refresh_row.addWidget(self.refresh_button)

        list_card = QFrame()
        list_card.setObjectName("card")
        list_layout = QVBoxLayout(list_card)
        list_layout.setContentsMargins(14, 14, 14, 14)
        list_layout.setSpacing(10)

        list_title = QLabel("Customer List")
        list_title.setAlignment(Qt.AlignCenter)
        list_title.setFont(QFont("Arial", 14, QFont.Bold))
        list_title.setObjectName("sectionTitle")
        list_layout.addWidget(list_title)
        list_layout.addLayout(refresh_row)

        self.customers_table = QTableWidget()
        self.customers_table.setColumnCount(5)
        self.customers_table.setHorizontalHeaderLabels(
            ["ID", "First Name", "Surname", "Email", "Phone"]
        )
        self.customers_table.setSelectionBehavior(self.customers_table.SelectRows)
        self.customers_table.setSelectionMode(self.customers_table.SingleSelection)
        self.customers_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.customers_table.itemSelectionChanged.connect(self.on_customer_selected)
        list_layout.addWidget(self.customers_table)

        self.placeholder_label = QLabel("Advanced customer tools coming soon")
        self.placeholder_label.setAlignment(Qt.AlignCenter)
        list_layout.addWidget(self.placeholder_label)

        self.form_card = form_card
        self.list_card = list_card

        self.list_card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.form_card.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)
        self.customers_table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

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
        self.selected_customer_id = None
        self.refresh_customers()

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
        self.form_card.setMinimumWidth(440)
        self.form_card.setMaximumWidth(520)

        splitter = QSplitter(Qt.Horizontal)
        splitter.setChildrenCollapsible(False)
        splitter.setHandleWidth(6)
        splitter.addWidget(self.list_card)
        splitter.addWidget(self.form_card)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes([1000, 480])
        self.body_layout.addWidget(splitter)

    def _apply_mobile_layout(self):
        self._clear_body_layout()
        self.page_card.setMaximumWidth(1100)
        self.form_card.setMinimumWidth(0)
        self.form_card.setMaximumWidth(16777215)
        self.body_layout.addWidget(self.list_card)
        self.body_layout.addWidget(self.form_card)

    def on_submit(self):
        first = self.first_name.text().strip()
        surname = self.surname.text().strip()
        email = self.email.text().strip()
        phone = self.phone.text().strip()
        address = self.address.toPlainText().strip()

        if not all([first, surname, email, phone, address]):
            self.status_label.setText("All fields are required.")
            return
        if not is_valid_email(email):
            self.status_label.setText("Enter a valid email address.")
            return
        if not is_valid_phone(phone):
            self.status_label.setText("Enter a valid phone number.")
            return

        try:
            customers_repo.add_customer(first, surname, email, phone, address)
            self.status_label.setText("Customer added successfully.")
            self.first_name.clear()
            self.surname.clear()
            self.email.clear()
            self.phone.clear()
            self.address.clear()
            self.refresh_customers()
        except Exception as exc:
            self.status_label.setText("Error adding customer.")
            show_db_error(self, "Could not add customer.", exc)

    def refresh_customers(self):
        try:
            customers = customers_repo.fetch_customers_full()
        except Exception as exc:
            self.status_label.setText("Error loading customers.")
            show_db_error(self, "Could not load customers.", exc)
            return
        search_text = self.customer_search.text().lower() if hasattr(self, "customer_search") else ""
        filtered = []
        for row in customers:
            customer_id, first, sure, email, phone, address = row
            combined = f"{customer_id} {first} {sure} {email} {phone} {address}".lower()
            if search_text and search_text not in combined:
                continue
            filtered.append(row)
        self.customers_table.setRowCount(len(filtered))
        for idx, (customer_id, first, sure, email, phone, _address) in enumerate(filtered):
            self.customers_table.setItem(idx, 0, QTableWidgetItem(str(customer_id)))
            self.customers_table.setItem(idx, 1, QTableWidgetItem(first))
            self.customers_table.setItem(idx, 2, QTableWidgetItem(sure))
            self.customers_table.setItem(idx, 3, QTableWidgetItem(email))
            self.customers_table.setItem(idx, 4, QTableWidgetItem(phone))
        if filtered:
            self.customers_table.selectRow(0)
            self.on_customer_selected()
        else:
            self.selected_customer_id = None

    def on_customer_selected(self):
        row = self.customers_table.currentRow()
        if row < 0:
            self.selected_customer_id = None
            return
        cid_item = self.customers_table.item(row, 0)
        if not cid_item:
            self.selected_customer_id = None
            return
        try:
            self.selected_customer_id = int(cid_item.text())
        except ValueError:
            self.selected_customer_id = None
            return

        self.first_name.setText(self.customers_table.item(row, 1).text())
        self.surname.setText(self.customers_table.item(row, 2).text())
        self.email.setText(self.customers_table.item(row, 3).text())
        self.phone.setText(self.customers_table.item(row, 4).text())
        try:
            customers = customers_repo.fetch_customers_full()
            for customer in customers:
                if customer[0] == self.selected_customer_id:
                    self.address.setText(customer[5])
                    break
        except Exception:
            pass

    def on_update_customer(self):
        if not self.selected_customer_id:
            self.status_label.setText("Select a customer to update.")
            return
        first = self.first_name.text().strip()
        surname = self.surname.text().strip()
        email = self.email.text().strip()
        phone = self.phone.text().strip()
        address = self.address.toPlainText().strip()
        if not all([first, surname, email, phone, address]):
            self.status_label.setText("All fields are required for updates.")
            return
        if not is_valid_email(email):
            self.status_label.setText("Enter a valid email address.")
            return
        if not is_valid_phone(phone):
            self.status_label.setText("Enter a valid phone number.")
            return
        try:
            updated = customers_repo.update_customer(
                self.selected_customer_id, first, surname, email, phone, address
            )
            if updated:
                self.status_label.setText("Customer updated.")
                self.refresh_customers()
            else:
                self.status_label.setText("Customer not found.")
        except Exception as exc:
            self.status_label.setText("Error updating customer.")
            show_db_error(self, "Could not update customer.", exc)
