from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (
    QComboBox,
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

from app.data.repositories import customers_repo, orders_repo, products_repo
from app.ui.components.dialogs import show_db_error
from app.ui.components.layouts import ResponsiveLayoutManager, build_centered_container
from app.utils.constants import ORDER_STATUSES
from app.utils.formatting import format_currency
from app.utils.validators import parse_date
from app.services import stock_service


class OrdersPage(QWidget):
    def __init__(self):
        super().__init__()
        self.breakpoint = 1300
        content_layout = QVBoxLayout()
        content_layout.setSpacing(16)
        content_layout.setContentsMargins(0, 0, 0, 0)

        page_title = QLabel("Orders")
        page_title.setAlignment(Qt.AlignCenter)
        page_title.setFont(QFont("Arial", 16, QFont.Bold))
        page_title.setObjectName("sectionTitle")
        content_layout.addWidget(page_title)

        self.add_card = QFrame()
        self.add_card.setObjectName("card")
        add_layout = QVBoxLayout(self.add_card)
        add_layout.setContentsMargins(14, 14, 14, 14)
        add_layout.setSpacing(10)

        self.title_label = QLabel("Add New Order")
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setFont(QFont("Arial", 14, QFont.Bold))
        self.title_label.setObjectName("sectionTitle")
        add_layout.addWidget(self.title_label)

        self.customer_combo = QComboBox()
        add_layout.addWidget(self.customer_combo)

        self.product_combo = QComboBox()
        add_layout.addWidget(self.product_combo)

        self.statuses = list(ORDER_STATUSES)
        self.status_combo = QComboBox()
        self.status_combo.addItems(self.statuses)
        add_layout.addWidget(self.status_combo)

        self.delivery_date_input = QLineEdit()
        self.delivery_date_input.setPlaceholderText("Delivery Date (YYYY-MM-DD, optional)")
        add_layout.addWidget(self.delivery_date_input)

        self.notes = QTextEdit()
        self.notes.setPlaceholderText("Notes (optional)")
        add_layout.addWidget(self.notes)

        buttons_row = QHBoxLayout()
        self.refresh_button = QPushButton("Refresh Lists")
        self.refresh_button.clicked.connect(self.load_lists)
        buttons_row.addWidget(self.refresh_button)

        self.submit_button = QPushButton("Submit Order")
        self.submit_button.clicked.connect(self.on_submit)
        buttons_row.addWidget(self.submit_button)
        add_layout.addLayout(buttons_row)

        self.status_label = QLabel("")
        self.status_label.setObjectName("statusLabel")
        add_layout.addWidget(self.status_label)

        self.list_card = QFrame()
        self.list_card.setObjectName("card")
        list_layout = QVBoxLayout(self.list_card)
        list_layout.setContentsMargins(14, 14, 14, 14)
        list_layout.setSpacing(10)

        list_title = QLabel("Orders List")
        list_title.setAlignment(Qt.AlignCenter)
        list_title.setFont(QFont("Arial", 14, QFont.Bold))
        list_title.setObjectName("sectionTitle")
        list_layout.addWidget(list_title)

        self.filter_row = QHBoxLayout()
        self.order_search = QLineEdit()
        self.order_search.setPlaceholderText("Search orders...")
        self.order_search.textChanged.connect(self.refresh_orders)
        self.filter_row.addWidget(self.order_search)

        self.status_filter = QComboBox()
        self.status_filter.addItems(["All"] + self.statuses)
        self.status_filter.currentIndexChanged.connect(self.refresh_orders)
        self.filter_row.addWidget(self.status_filter)

        self.refresh_orders_button = QPushButton("Refresh Orders")
        self.refresh_orders_button.clicked.connect(self.refresh_orders)
        self.filter_row.addWidget(self.refresh_orders_button)
        list_layout.addLayout(self.filter_row)

        self.date_filter_row = QHBoxLayout()
        self.start_date_filter = QLineEdit()
        self.start_date_filter.setPlaceholderText("Start date (YYYY-MM-DD)")
        self.date_filter_row.addWidget(self.start_date_filter)

        self.end_date_filter = QLineEdit()
        self.end_date_filter.setPlaceholderText("End date (YYYY-MM-DD)")
        self.date_filter_row.addWidget(self.end_date_filter)

        self.apply_date_filter_button = QPushButton("Apply Dates")
        self.apply_date_filter_button.clicked.connect(self.refresh_orders)
        self.date_filter_row.addWidget(self.apply_date_filter_button)
        list_layout.addLayout(self.date_filter_row)

        self.orders_table = QTableWidget()
        self.orders_table.setColumnCount(6)
        self.orders_table.setHorizontalHeaderLabels(
            ["Order ID", "Customer", "Product", "Status", "Order Date", "Delivery Date"]
        )
        self.orders_table.setSelectionBehavior(self.orders_table.SelectRows)
        self.orders_table.setSelectionMode(self.orders_table.SingleSelection)
        self.orders_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.orders_table.itemSelectionChanged.connect(self.sync_selected_order_fields)
        list_layout.addWidget(self.orders_table)

        self.edit_card = QFrame()
        self.edit_card.setObjectName("card")
        edit_layout = QVBoxLayout(self.edit_card)
        edit_layout.setContentsMargins(14, 14, 14, 14)
        edit_layout.setSpacing(10)

        edit_title = QLabel("Edit Selected Order")
        edit_title.setAlignment(Qt.AlignCenter)
        edit_title.setFont(QFont("Arial", 14, QFont.Bold))
        edit_title.setObjectName("sectionTitle")
        edit_layout.addWidget(edit_title)

        self.update_status_combo = QComboBox()
        self.update_status_combo.addItems(self.statuses)
        edit_layout.addWidget(self.update_status_combo)

        self.update_delivery_date = QLineEdit()
        self.update_delivery_date.setPlaceholderText("Delivery Date (YYYY-MM-DD, optional)")
        edit_layout.addWidget(self.update_delivery_date)

        self.update_notes = QTextEdit()
        self.update_notes.setPlaceholderText("Notes (optional)")
        edit_layout.addWidget(self.update_notes)

        update_row = QHBoxLayout()
        self.update_status_button = QPushButton("Update Order")
        self.update_status_button.clicked.connect(self.on_update_status)
        update_row.addWidget(self.update_status_button)
        edit_layout.addLayout(update_row)

        self.tools_label = QLabel("More order tools coming soon")
        self.tools_label.setAlignment(Qt.AlignCenter)
        edit_layout.addWidget(self.tools_label)

        self.list_card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.orders_table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        self.right_column = QWidget()
        self.right_column.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)
        right_layout = QVBoxLayout(self.right_column)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(12)
        right_layout.addWidget(self.add_card)
        right_layout.addWidget(self.edit_card)
        right_layout.addStretch(1)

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
        self.filtered_orders = []
        self.load_lists()
        self.refresh_orders()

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
        self.page_card.setMaximumWidth(1600)
        self.right_column.setMinimumWidth(440)
        self.right_column.setMaximumWidth(520)
        self.add_card.setMaximumWidth(520)
        self.edit_card.setMaximumWidth(520)

        splitter = QSplitter(Qt.Horizontal)
        splitter.setChildrenCollapsible(False)
        splitter.setHandleWidth(6)
        splitter.addWidget(self.list_card)
        splitter.addWidget(self.right_column)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes([1000, 480])
        self.body_layout.addWidget(splitter)

    def _apply_mobile_layout(self):
        self._clear_body_layout()
        self.page_card.setMaximumWidth(1100)
        self.right_column.setMinimumWidth(0)
        self.right_column.setMaximumWidth(16777215)
        self.add_card.setMaximumWidth(16777215)
        self.edit_card.setMaximumWidth(16777215)
        self.body_layout.addWidget(self.list_card)
        self.body_layout.addWidget(self.right_column)

    def load_lists(self):
        self.customer_combo.clear()
        self.product_combo.clear()
        try:
            customers = customers_repo.fetch_customers()
            products = products_repo.fetch_products()
        except Exception as exc:
            self.status_label.setText("Error loading customers/products.")
            show_db_error(self, "Could not load customers/products.", exc)
            customers = []
            products = []
        if not customers:
            self.customer_combo.addItem("No customers found", None)
        else:
            for customer_id, first, sure in customers:
                self.customer_combo.addItem(f"{first} {sure} (ID {customer_id})", customer_id)
        if not products:
            self.product_combo.addItem("No products found", None)
        else:
            for product_id, name, price, _notes in products:
                display = f"{name} ({format_currency(price)})"
                self.product_combo.addItem(display, product_id)

    def on_submit(self):
        customer_id = self.customer_combo.currentData()
        product_id = self.product_combo.currentData()
        status = self.status_combo.currentText()
        notes_text = self.notes.toPlainText().strip() or None
        delivery_text = self.delivery_date_input.text().strip()
        delivery_date = None
        if delivery_text:
            parsed = parse_date(delivery_text)
            if not parsed:
                self.status_label.setText("Delivery date must be YYYY-MM-DD.")
                return
            delivery_date = parsed.strftime("%Y-%m-%d")

        if customer_id is None:
            self.status_label.setText("Please add/select a customer first.")
            return
        if product_id is None:
            self.status_label.setText("Please add/select a product first.")
            return
        try:
            # Reserve stock before creating the order; rollback if creation fails
            stock_service.consume(product_id, 1, reason="order", note=f"Order for customer {customer_id}")
            try:
                orders_repo.add_order(customer_id, product_id, status, notes_text, delivery_date)
            except Exception:
                # Roll back the stock change if order creation fails
                stock_service.restock(product_id, 1, note="Rollback failed order creation")
                raise
            self.status_label.setText("Order created successfully.")
            self.notes.clear()
            self.status_combo.setCurrentIndex(0)
            self.delivery_date_input.clear()
            self.refresh_orders()
        except ValueError as exc:
            self.status_label.setText(str(exc))
        except Exception as exc:
            self.status_label.setText("Error creating order.")
            show_db_error(self, "Could not create order.", exc)

    def refresh_orders(self):
        try:
            orders = orders_repo.fetch_orders()
        except Exception as exc:
            self.status_label.setText("Error loading orders.")
            show_db_error(self, "Could not load orders.", exc)
            return

        search_text = self.order_search.text().lower() if hasattr(self, "order_search") else ""
        status_filter = self.status_filter.currentText() if hasattr(self, "status_filter") else "All"
        start_text = self.start_date_filter.text().strip() if hasattr(self, "start_date_filter") else ""
        end_text = self.end_date_filter.text().strip() if hasattr(self, "end_date_filter") else ""
        start_date = parse_date(start_text) if start_text else None
        end_date = parse_date(end_text) if end_text else None
        if start_text and not start_date:
            self.status_label.setText("Start date must be YYYY-MM-DD.")
            return
        if end_text and not end_date:
            self.status_label.setText("End date must be YYYY-MM-DD.")
            return
        if start_date and end_date and end_date < start_date:
            self.status_label.setText("End date cannot be before start date.")
            return

        filtered = []
        for order in orders:
            order_id, customer, product, status, order_date, delivery_date, notes = order
            if status_filter != "All" and status != status_filter:
                continue
            combined = (
                f"{order_id} {customer} {product} {status} {order_date} "
                f"{delivery_date or ''} {notes or ''}"
            ).lower()
            if search_text and search_text not in combined:
                continue
            if start_date or end_date:
                order_date_value = parse_date(order_date)
                if not order_date_value:
                    continue
                if start_date and order_date_value < start_date:
                    continue
                if end_date and order_date_value > end_date:
                    continue
            filtered.append(order)

        self.filtered_orders = filtered
        self.orders_table.setRowCount(len(filtered))
        for row_idx, (order_id, customer, product, status, order_date, delivery_date, _notes) in enumerate(
            filtered
        ):
            self.orders_table.setItem(row_idx, 0, QTableWidgetItem(str(order_id)))
            self.orders_table.setItem(row_idx, 1, QTableWidgetItem(customer))
            self.orders_table.setItem(row_idx, 2, QTableWidgetItem(product))
            self.orders_table.setItem(row_idx, 3, QTableWidgetItem(status))
            self.orders_table.setItem(row_idx, 4, QTableWidgetItem(order_date))
            self.orders_table.setItem(row_idx, 5, QTableWidgetItem(delivery_date or ""))
        if filtered:
            self.orders_table.selectRow(0)
            self.sync_selected_order_fields()
        else:
            self.update_delivery_date.clear()
            self.update_notes.clear()

    def sync_selected_order_fields(self):
        row = self.orders_table.currentRow()
        if row < 0:
            return
        status_item = self.orders_table.item(row, 3)
        if status_item:
            status_text = status_item.text()
            idx = self.update_status_combo.findText(status_text)
            if idx >= 0:
                self.update_status_combo.setCurrentIndex(idx)
        order = None
        if hasattr(self, "filtered_orders") and row < len(self.filtered_orders):
            order = self.filtered_orders[row]
        if order:
            _order_id, _customer, _product, _status, _order_date, delivery_date, notes = order
            self.update_delivery_date.setText(delivery_date or "")
            self.update_notes.setPlainText(notes or "")
        else:
            self.update_delivery_date.clear()
            self.update_notes.clear()

    def get_selected_order_id(self):
        selected = self.orders_table.currentRow()
        if selected < 0:
            return None
        item = self.orders_table.item(selected, 0)
        if not item:
            return None
        try:
            return int(item.text())
        except ValueError:
            return None

    def on_update_status(self):
        order_id = self.get_selected_order_id()
        if order_id is None:
            self.status_label.setText("Please select an order to update.")
            return
        new_status = self.update_status_combo.currentText()
        notes_text = self.update_notes.toPlainText().strip() or None
        delivery_text = self.update_delivery_date.text().strip()
        delivery_date = None
        if delivery_text:
            parsed = parse_date(delivery_text)
            if not parsed:
                self.status_label.setText("Delivery date must be YYYY-MM-DD.")
                return
            delivery_date = parsed.strftime("%Y-%m-%d")
        try:
            updated = orders_repo.update_order(order_id, new_status, notes_text, delivery_date)
            if updated:
                self.status_label.setText(f"Order {order_id} updated.")
                self.refresh_orders()
            else:
                self.status_label.setText(f"No order found with ID {order_id}.")
        except Exception as exc:
            self.status_label.setText("Error updating order.")
            show_db_error(self, "Could not update order.", exc)
