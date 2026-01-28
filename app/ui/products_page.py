from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSplitter,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from app.data.repositories import products_repo
from app.ui.components.dialogs import show_db_error
from app.ui.components.layouts import ResponsiveLayoutManager, build_centered_container
from app.utils.formatting import format_currency
from app.utils.permissions import is_admin


class AddProductView(QWidget):
    def __init__(self, on_change=None):
        super().__init__()
        self.on_change = on_change
        layout = QVBoxLayout()
        layout.setSpacing(8)
        layout.setContentsMargins(0, 0, 0, 0)
        self.title_label = QLabel("Add Product")
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setFont(QFont("Arial", 14, QFont.Bold))
        self.title_label.setObjectName("sectionTitle")
        layout.addWidget(self.title_label)

        self.product_name = QLineEdit()
        self.product_name.setPlaceholderText("Product Name")
        layout.addWidget(self.product_name)

        self.product_price = QLineEdit()
        self.product_price.setPlaceholderText("Product Price")
        layout.addWidget(self.product_price)

        self.product_notes = QTextEdit()
        self.product_notes.setPlaceholderText("Notes (optional)")
        layout.addWidget(self.product_notes)

        self.status_label = QLabel("")
        self.status_label.setObjectName("statusLabel")
        layout.addWidget(self.status_label)

        self.add_button = QPushButton("Add Product")
        self.add_button.clicked.connect(self.on_add_product)
        layout.addWidget(self.add_button)

        self.setLayout(layout)

    def on_add_product(self):
        name = self.product_name.text().strip()
        price = self.product_price.text().strip()
        notes = self.product_notes.toPlainText().strip() or None
        if not name or not price:
            self.status_label.setText("Name and price are required.")
            return
        try:
            price_value = float(price)
        except ValueError:
            self.status_label.setText("Price must be numeric.")
            return
        if price_value <= 0:
            self.status_label.setText("Price must be greater than 0.")
            return

        try:
            products_repo.add_product(name, price, notes)
            self.status_label.setText(f"Product added: {name}")
            self.product_name.clear()
            self.product_price.clear()
            self.product_notes.clear()
            if self.on_change:
                self.on_change()
        except Exception as exc:
            self.status_label.setText("Error adding product.")
            show_db_error(self, "Could not add product.", exc)


class DeleteProductView(QWidget):
    def __init__(self, on_change=None):
        super().__init__()
        self.on_change = on_change
        self.selected_product_id = None
        layout = QVBoxLayout()
        layout.setSpacing(8)
        layout.setContentsMargins(0, 0, 0, 0)
        self.title_label = QLabel("Delete Product")
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setFont(QFont("Arial", 14, QFont.Bold))
        self.title_label.setObjectName("sectionTitle")
        layout.addWidget(self.title_label)

        self.product_id = QLineEdit()
        self.product_id.setPlaceholderText("Product ID")
        layout.addWidget(self.product_id)

        self.status_label = QLabel("")
        self.status_label.setObjectName("statusLabel")
        layout.addWidget(self.status_label)

        self.delete_button = QPushButton("Delete Product")
        self.delete_button.clicked.connect(self.on_delete_product)
        layout.addWidget(self.delete_button)

        self.setLayout(layout)

    def set_selected_product(self, product_id):
        self.selected_product_id = product_id
        if product_id is not None:
            self.product_id.setText(str(product_id))

    def on_delete_product(self):
        pid = self.selected_product_id
        if pid is None:
            product_id_text = self.product_id.text().strip()
            if not product_id_text:
                self.status_label.setText("Please enter a Product ID.")
                return
            try:
                pid = int(product_id_text)
            except ValueError:
                self.status_label.setText("Product ID must be a number.")
                return

        reply = QMessageBox.question(
            self,
            "Confirm Delete",
            f"Delete product ID {pid}?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply != QMessageBox.Yes:
            return

        try:
            deleted = products_repo.delete_product(pid)
            if deleted:
                self.status_label.setText(f"Product deleted (ID {pid}).")
                self.product_id.clear()
                self.selected_product_id = None
                if self.on_change:
                    self.on_change()
            else:
                self.status_label.setText(f"No product found with ID {pid}.")
        except Exception as exc:
            self.status_label.setText("Error deleting product.")
            show_db_error(self, "Could not delete product.", exc)


class ProductsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.breakpoint = 1300
        content_layout = QVBoxLayout()
        content_layout.setSpacing(16)
        content_layout.setContentsMargins(0, 0, 0, 0)

        title = QLabel("Products")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setObjectName("sectionTitle")
        content_layout.addWidget(title)

        search_row = QHBoxLayout()
        self.product_search = QLineEdit()
        self.product_search.setPlaceholderText("Search products...")
        self.product_search.textChanged.connect(self.refresh_products)
        search_row.addWidget(self.product_search)

        self.refresh_products_button = QPushButton("Refresh Products")
        self.refresh_products_button.clicked.connect(self.refresh_products)
        search_row.addWidget(self.refresh_products_button)

        self.product_list = QListWidget()
        self.product_list.itemSelectionChanged.connect(self.on_product_selected)

        self.list_card = QFrame()
        self.list_card.setObjectName("card")
        list_layout = QVBoxLayout(self.list_card)
        list_layout.setContentsMargins(14, 14, 14, 14)
        list_layout.setSpacing(10)

        list_title = QLabel("Product List")
        list_title.setAlignment(Qt.AlignCenter)
        list_title.setFont(QFont("Arial", 14, QFont.Bold))
        list_title.setObjectName("sectionTitle")
        list_layout.addWidget(list_title)
        list_layout.addLayout(search_row)
        list_layout.addWidget(self.product_list)

        add_product = AddProductView(on_change=self.refresh_products)
        delete_product = DeleteProductView(on_change=self.refresh_products)
        self.delete_product_view = delete_product
        self.actions_card = QFrame()
        self.actions_card.setObjectName("card")
        actions_layout = QVBoxLayout(self.actions_card)
        actions_layout.setContentsMargins(14, 14, 14, 14)
        actions_layout.setSpacing(12)
        actions_layout.addWidget(add_product)
        actions_layout.addWidget(delete_product)

        self.edit_card = QFrame()
        self.edit_card.setObjectName("card")
        edit_layout = QVBoxLayout(self.edit_card)
        edit_layout.setContentsMargins(14, 14, 14, 14)
        edit_layout.setSpacing(10)

        edit_title = QLabel("Edit Product")
        edit_title.setAlignment(Qt.AlignCenter)
        edit_title.setFont(QFont("Arial", 14, QFont.Bold))
        edit_title.setObjectName("sectionTitle")
        edit_layout.addWidget(edit_title)

        self.edit_name = QLineEdit()
        self.edit_name.setPlaceholderText("Product Name")
        edit_layout.addWidget(self.edit_name)

        self.edit_price = QLineEdit()
        self.edit_price.setPlaceholderText("Product Price")
        edit_layout.addWidget(self.edit_price)

        self.edit_notes = QTextEdit()
        self.edit_notes.setPlaceholderText("Notes (optional)")
        edit_layout.addWidget(self.edit_notes)

        self.edit_status = QLabel("")
        self.edit_status.setObjectName("statusLabel")
        edit_layout.addWidget(self.edit_status)

        update_row = QHBoxLayout()
        self.update_product_button = QPushButton("Update Product")
        self.update_product_button.clicked.connect(self.on_update_product)
        update_row.addWidget(self.update_product_button)
        edit_layout.addLayout(update_row)

        self.list_card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.product_list.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        self.right_column = QWidget()
        self.right_column.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)
        right_layout = QVBoxLayout(self.right_column)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(12)
        right_layout.addWidget(self.actions_card)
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
        self.refresh_products()

    def set_role(self, role):
        self.delete_product_view.setEnabled(is_admin(role))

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
        self.actions_card.setMaximumWidth(520)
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
        self.actions_card.setMaximumWidth(16777215)
        self.edit_card.setMaximumWidth(16777215)
        self.body_layout.addWidget(self.list_card)
        self.body_layout.addWidget(self.right_column)

    def refresh_products(self):
        self.product_list.clear()
        try:
            self.all_products = products_repo.fetch_products()
        except Exception as exc:
            self.product_list.addItem("Error loading products.")
            show_db_error(self, "Could not load products.", exc)
            return

        search_text = self.product_search.text().lower() if hasattr(self, "product_search") else ""
        filtered = []
        for product_id, name, price, notes in getattr(self, "all_products", []):
            combined = f"{product_id} {name} {price} {notes}".lower()
            if search_text and search_text not in combined:
                continue
            filtered.append((product_id, name, price, notes))

        if not filtered:
            self.product_list.addItem("No products available.")
            self.delete_product_view.set_selected_product(None)
            self.edit_name.clear()
            self.edit_price.clear()
            self.edit_notes.clear()
            return
        for product_id, name, price, notes in filtered:
            display = f"ID {product_id}: {name} - {format_currency(price)}"
            if notes:
                display += f" ({notes})"
            item = QListWidgetItem(display)
            item.setData(Qt.UserRole, product_id)
            self.product_list.addItem(item)
        self.product_list.setCurrentRow(0)
        self.on_product_selected()

    def on_product_selected(self):
        current_item = self.product_list.currentItem()
        if not current_item:
            self.delete_product_view.set_selected_product(None)
            return
        product_id = current_item.data(Qt.UserRole)
        if product_id is None:
            self.delete_product_view.set_selected_product(None)
            return
        self.delete_product_view.set_selected_product(product_id)
        for product in getattr(self, "all_products", []):
            prod_id, name, price, notes = product
            if prod_id == product_id:
                self.edit_name.setText(name)
                self.edit_price.setText(str(price))
                self.edit_notes.setText(notes if notes else "")
                break

    def on_update_product(self):
        current_item = self.product_list.currentItem()
        if not current_item:
            self.edit_status.setText("Select a product to update.")
            return
        product_id = current_item.data(Qt.UserRole)
        if product_id is None:
            self.edit_status.setText("Select a product to update.")
            return
        name = self.edit_name.text().strip()
        price = self.edit_price.text().strip()
        notes = self.edit_notes.toPlainText().strip() or None
        if not name or not price:
            self.edit_status.setText("Name and price are required.")
            return
        try:
            price_value = float(price)
        except ValueError:
            self.edit_status.setText("Price must be numeric.")
            return
        if price_value <= 0:
            self.edit_status.setText("Price must be greater than 0.")
            return
        try:
            updated = products_repo.update_product(product_id, name, price, notes)
            if updated:
                self.edit_status.setText("Product updated.")
                self.refresh_products()
            else:
                self.edit_status.setText("Product not found.")
        except Exception as exc:
            self.edit_status.setText("Error updating product.")
            show_db_error(self, "Could not update product.", exc)
