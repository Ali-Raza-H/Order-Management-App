from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor
from PyQt5.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QSplitter,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
    QSizePolicy,
    QHeaderView,
)

from app.services import stock_service
from app.ui.components.dialogs import show_db_error
from app.ui.components.layouts import ResponsiveLayoutManager, build_centered_container


class StockPage(QWidget):
    def __init__(self):
        super().__init__()
        self.breakpoint = 1300
        self.stock_rows = []

        content_layout = QVBoxLayout()
        content_layout.setSpacing(16)
        content_layout.setContentsMargins(0, 0, 0, 0)

        title = QLabel("Stock")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setObjectName("sectionTitle")
        content_layout.addWidget(title)

        # Summary card
        summary_card = QFrame()
        summary_card.setObjectName("card")
        summary_layout = QHBoxLayout(summary_card)
        summary_layout.setContentsMargins(14, 14, 14, 14)
        summary_layout.setSpacing(12)
        self.low_stock_label = QLabel("Low stock items: 0")
        self.low_stock_label.setObjectName("statusLabel")
        summary_layout.addWidget(self.low_stock_label)
        self.refresh_button = QPushButton("Refresh Stock")
        self.refresh_button.clicked.connect(self.refresh_stock)
        summary_layout.addWidget(self.refresh_button)
        summary_layout.addStretch(1)

        # Stock table card
        self.table_card = QFrame()
        self.table_card.setObjectName("card")
        table_layout = QVBoxLayout(self.table_card)
        table_layout.setContentsMargins(14, 14, 14, 14)
        table_layout.setSpacing(10)

        table_title = QLabel("Product Stock")
        table_title.setAlignment(Qt.AlignCenter)
        table_title.setFont(QFont("Arial", 14, QFont.Bold))
        table_title.setObjectName("sectionTitle")
        table_layout.addWidget(table_title)

        self.stock_table = QTableWidget()
        self.stock_table.setColumnCount(6)
        self.stock_table.setHorizontalHeaderLabels(
            ["ID", "Name", "Stock", "Reorder Point", "Reorder Qty", "Status"]
        )
        self.stock_table.setSelectionBehavior(self.stock_table.SelectRows)
        self.stock_table.setSelectionMode(self.stock_table.SingleSelection)
        self.stock_table.itemSelectionChanged.connect(self.on_product_selected)
        self.stock_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table_layout.addWidget(self.stock_table)

        # Right column actions
        self.actions_card = QFrame()
        self.actions_card.setObjectName("card")
        actions_layout = QVBoxLayout(self.actions_card)
        actions_layout.setContentsMargins(14, 14, 14, 14)
        actions_layout.setSpacing(10)

        actions_title = QLabel("Adjust Stock")
        actions_title.setAlignment(Qt.AlignCenter)
        actions_title.setFont(QFont("Arial", 14, QFont.Bold))
        actions_title.setObjectName("sectionTitle")
        actions_layout.addWidget(actions_title)

        self.selected_label = QLabel("Select a product to adjust stock.")
        self.selected_label.setObjectName("statusLabel")
        actions_layout.addWidget(self.selected_label)

        grid = QGridLayout()
        grid.setHorizontalSpacing(8)
        grid.setVerticalSpacing(8)

        amount_label = QLabel("Amount")
        self.amount_spin = QSpinBox()
        self.amount_spin.setMinimum(1)
        self.amount_spin.setMaximum(100000)
        grid.addWidget(amount_label, 0, 0)
        grid.addWidget(self.amount_spin, 0, 1)

        note_label = QLabel("Note")
        self.note_text = QTextEdit()
        self.note_text.setPlaceholderText("Optional note")
        self.note_text.setFixedHeight(60)
        grid.addWidget(note_label, 1, 0, Qt.AlignTop)
        grid.addWidget(self.note_text, 1, 1)

        actions_layout.addLayout(grid)

        btn_row = QHBoxLayout()
        self.restock_button = QPushButton("Add Stock")
        self.restock_button.clicked.connect(self.handle_restock)
        btn_row.addWidget(self.restock_button)
        self.consume_button = QPushButton("Remove Stock")
        self.consume_button.clicked.connect(self.handle_consume)
        btn_row.addWidget(self.consume_button)
        actions_layout.addLayout(btn_row)

        threshold_card = QFrame()
        threshold_card.setObjectName("card")
        threshold_layout = QVBoxLayout(threshold_card)
        threshold_layout.setContentsMargins(14, 14, 14, 14)
        threshold_layout.setSpacing(10)

        th_title = QLabel("Reorder Settings")
        th_title.setAlignment(Qt.AlignCenter)
        th_title.setFont(QFont("Arial", 14, QFont.Bold))
        th_title.setObjectName("sectionTitle")
        threshold_layout.addWidget(th_title)

        th_grid = QGridLayout()
        th_grid.setHorizontalSpacing(8)
        th_grid.setVerticalSpacing(8)

        self.reorder_point_spin = QSpinBox()
        self.reorder_point_spin.setMinimum(0)
        self.reorder_point_spin.setMaximum(100000)
        self.reorder_qty_spin = QSpinBox()
        self.reorder_qty_spin.setMinimum(0)
        self.reorder_qty_spin.setMaximum(100000)

        th_grid.addWidget(QLabel("Reorder point"), 0, 0)
        th_grid.addWidget(self.reorder_point_spin, 0, 1)
        th_grid.addWidget(QLabel("Reorder qty"), 1, 0)
        th_grid.addWidget(self.reorder_qty_spin, 1, 1)

        threshold_layout.addLayout(th_grid)

        self.update_thresholds_button = QPushButton("Update Settings")
        self.update_thresholds_button.clicked.connect(self.handle_threshold_update)
        threshold_layout.addWidget(self.update_thresholds_button)

        self.status_label = QLabel("")
        self.status_label.setObjectName("statusLabel")
        actions_layout.addWidget(self.status_label)

        actions_layout.addWidget(threshold_card)
        actions_layout.addStretch(1)

        # History card
        self.history_card = QFrame()
        self.history_card.setObjectName("card")
        history_layout = QVBoxLayout(self.history_card)
        history_layout.setContentsMargins(14, 14, 14, 14)
        history_layout.setSpacing(10)

        history_title = QLabel("Recent Stock Activity")
        history_title.setAlignment(Qt.AlignCenter)
        history_title.setFont(QFont("Arial", 14, QFont.Bold))
        history_title.setObjectName("sectionTitle")
        history_layout.addWidget(history_title)

        self.history_table = QTableWidget()
        self.history_table.setColumnCount(6)
        self.history_table.setHorizontalHeaderLabels(
            ["ID", "Product", "Delta", "Reason", "Note", "Created"]
        )
        self.history_table.setSelectionMode(self.history_table.NoSelection)
        self.history_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        history_layout.addWidget(self.history_table)

        # Layout container
        self.list_card = self.table_card
        self.right_column = QWidget()
        right_layout = QVBoxLayout(self.right_column)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(12)
        right_layout.addWidget(self.actions_card)
        right_layout.addWidget(self.history_card)
        right_layout.addStretch(1)

        self.body_container = QWidget()
        self.body_layout = QVBoxLayout(self.body_container)
        self.body_layout.setContentsMargins(0, 0, 0, 0)
        self.body_layout.setSpacing(12)
        content_layout.addWidget(summary_card)
        content_layout.addWidget(self.body_container)

        wrapped, self.page_card, page_inner = build_centered_container(max_width=1200, padding=18)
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
        self.refresh_stock()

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
        splitter = QSplitter(Qt.Horizontal)
        splitter.setChildrenCollapsible(False)
        splitter.setHandleWidth(6)
        splitter.addWidget(self.list_card)
        splitter.addWidget(self.right_column)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes([1000, 520])
        self.body_layout.addWidget(splitter)

    def _apply_mobile_layout(self):
        self._clear_body_layout()
        self.page_card.setMaximumWidth(1100)
        self.body_layout.addWidget(self.list_card)
        self.body_layout.addWidget(self.right_column)

    # Data operations
    def refresh_stock(self):
        try:
            self.stock_rows = stock_service.list_stock()
            low_items = stock_service.low_stock()
        except Exception as exc:
            self.status_label.setText("Error loading stock.")
            show_db_error(self, "Could not load stock data.", exc)
            return

        self.low_stock_label.setText(f"Low stock items: {len(low_items)}")
        self.stock_table.setRowCount(len(self.stock_rows))
        for row_idx, row in enumerate(self.stock_rows):
            pid = row["product_id"]
            name = row["name"]
            stock = row["stock_on_hand"]
            rp = row["reorder_point"]
            rq = row["reorder_qty"]
            status_text = "Low" if row["is_low"] else "OK"
            items = [
                QTableWidgetItem(str(pid)),
                QTableWidgetItem(name),
                QTableWidgetItem(str(stock)),
                QTableWidgetItem(str(rp)),
                QTableWidgetItem(str(rq)),
                QTableWidgetItem(status_text),
            ]
            if row["is_low"]:
                for item in items:
                    item.setBackground(QColor("#402020"))
                    item.setForeground(QColor("#ffb0b0"))
            for col, item in enumerate(items):
                self.stock_table.setItem(row_idx, col, item)

        if self.stock_rows:
            self.stock_table.selectRow(0)
            self.on_product_selected()
        self.refresh_history()

    def refresh_history(self, product_id=None):
        try:
            txns = stock_service.get_transactions(product_id, limit=50)
        except Exception as exc:
            self.status_label.setText("Error loading history.")
            show_db_error(self, "Could not load stock history.", exc)
            return
        self.history_table.setRowCount(len(txns))
        for idx, row in enumerate(txns):
            tx_id, pid, name, delta, reason, note, created = row
            entries = [
                QTableWidgetItem(str(tx_id)),
                QTableWidgetItem(name),
                QTableWidgetItem(str(delta)),
                QTableWidgetItem(reason),
                QTableWidgetItem(note or ""),
                QTableWidgetItem(created),
            ]
            for col, item in enumerate(entries):
                self.history_table.setItem(idx, col, item)

    def _current_selection(self):
        row = self.stock_table.currentRow()
        if row < 0 or row >= len(self.stock_rows):
            return None
        return self.stock_rows[row]

    def on_product_selected(self):
        selection = self._current_selection()
        if not selection:
            self.selected_label.setText("Select a product to adjust stock.")
            return
        self.selected_label.setText(
            f"Selected: {selection['name']} (Stock: {selection['stock_on_hand']})"
        )
        self.reorder_point_spin.setValue(selection["reorder_point"])
        self.reorder_qty_spin.setValue(selection["reorder_qty"])
        self.refresh_history(selection["product_id"])

    def handle_restock(self):
        selection = self._current_selection()
        if not selection:
            self.status_label.setText("Select a product first.")
            return
        amount = self.amount_spin.value()
        note = self.note_text.toPlainText().strip() or None
        try:
            stock_service.restock(selection["product_id"], amount, note)
            self.status_label.setText("Stock added.")
            self.refresh_stock()
        except ValueError as exc:
            self.status_label.setText(str(exc))
        except Exception as exc:
            self.status_label.setText("Error updating stock.")
            show_db_error(self, "Could not update stock.", exc)

    def handle_consume(self):
        selection = self._current_selection()
        if not selection:
            self.status_label.setText("Select a product first.")
            return
        amount = self.amount_spin.value()
        note = self.note_text.toPlainText().strip() or None
        try:
            stock_service.consume(selection["product_id"], amount, reason="adjustment", note=note)
            self.status_label.setText("Stock reduced.")
            self.refresh_stock()
        except ValueError as exc:
            self.status_label.setText(str(exc))
        except Exception as exc:
            self.status_label.setText("Error updating stock.")
            show_db_error(self, "Could not update stock.", exc)

    def handle_threshold_update(self):
        selection = self._current_selection()
        if not selection:
            self.status_label.setText("Select a product first.")
            return
        rp = self.reorder_point_spin.value()
        rq = self.reorder_qty_spin.value()
        try:
            stock_service.update_thresholds(selection["product_id"], rp, rq)
            self.status_label.setText("Reorder settings updated.")
            self.refresh_stock()
        except ValueError as exc:
            self.status_label.setText(str(exc))
        except Exception as exc:
            self.status_label.setText("Error saving settings.")
            show_db_error(self, "Could not save reorder settings.", exc)
