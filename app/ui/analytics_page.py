from datetime import datetime, timedelta

from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from app.data.repositories import products_repo
from app.services import analytics_service
from app.ui.components.dialogs import show_db_error
from app.ui.components.layouts import ResponsiveLayoutManager, build_centered_container
from app.utils.constants import DATE_FORMAT, ORDER_STATUSES
from app.utils.formatting import format_currency
from app.utils.validators import parse_date


class AnalyticsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.breakpoint = 1300
        self.statuses = list(ORDER_STATUSES)

        content_layout = QVBoxLayout()
        content_layout.setSpacing(16)
        content_layout.setContentsMargins(0, 0, 0, 0)

        self.title_label = QLabel("Analytics")
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setFont(QFont("Arial", 14, QFont.Bold))
        self.title_label.setObjectName("sectionTitle")
        content_layout.addWidget(self.title_label)

        filters_card = QFrame()
        filters_card.setObjectName("card")
        filters_layout = QVBoxLayout(filters_card)
        filters_layout.setContentsMargins(14, 14, 14, 14)
        filters_layout.setSpacing(10)

        filters_row = QHBoxLayout()
        range_label = QLabel("Date Range")
        filters_row.addWidget(range_label)
        self.range_combo = QComboBox()
        self.range_combo.addItems(["All Time", "This Month", "Last 30 Days", "This Year", "Custom"])
        self.range_combo.currentIndexChanged.connect(self.on_range_changed)
        filters_row.addWidget(self.range_combo)

        self.start_date_input = QLineEdit()
        self.start_date_input.setPlaceholderText("Start date (YYYY-MM-DD)")
        filters_row.addWidget(self.start_date_input)

        self.end_date_input = QLineEdit()
        self.end_date_input.setPlaceholderText("End date (YYYY-MM-DD)")
        filters_row.addWidget(self.end_date_input)

        product_label = QLabel("Product")
        filters_row.addWidget(product_label)
        self.product_filter = QComboBox()
        filters_row.addWidget(self.product_filter)

        self.apply_filters_button = QPushButton("Apply Filters")
        self.apply_filters_button.clicked.connect(self.refresh_analytics)
        filters_row.addWidget(self.apply_filters_button)

        filters_layout.addLayout(filters_row)

        self.analytics_status = QLabel("")
        self.analytics_status.setObjectName("statusLabel")
        filters_layout.addWidget(self.analytics_status)
        content_layout.addWidget(filters_card)

        self.kpi_labels = {}
        kpi_card = QFrame()
        kpi_card.setObjectName("card")
        kpi_layout = QVBoxLayout(kpi_card)
        kpi_layout.setContentsMargins(14, 14, 14, 14)
        kpi_layout.setSpacing(10)

        kpi_title = QLabel("Key Metrics")
        kpi_title.setAlignment(Qt.AlignCenter)
        kpi_title.setFont(QFont("Arial", 14, QFont.Bold))
        kpi_title.setObjectName("sectionTitle")
        kpi_layout.addWidget(kpi_title)

        kpi_grid = QGridLayout()
        self.kpi_labels["orders"] = QLabel("Total Orders: 0")
        self.kpi_labels["customers"] = QLabel("Total Customers: 0")
        self.kpi_labels["products"] = QLabel("Total Products: 0")
        self.kpi_labels["revenue"] = QLabel("Total Revenue: GBP 0.00")
        self.kpi_labels["avg_order"] = QLabel("Average Order Value: GBP 0.00")
        self.kpi_labels["completed_rate"] = QLabel("Completed Order Rate: 0.0%")
        self.kpi_labels["pending_rate"] = QLabel("Pending Order Rate: 0.0%")
        self.kpi_labels["pending_completed"] = QLabel("Pending to Completed Ratio: N/A")

        kpi_grid.addWidget(self.kpi_labels["orders"], 0, 0)
        kpi_grid.addWidget(self.kpi_labels["customers"], 0, 1)
        kpi_grid.addWidget(self.kpi_labels["products"], 0, 2)
        kpi_grid.addWidget(self.kpi_labels["revenue"], 0, 3)
        kpi_grid.addWidget(self.kpi_labels["avg_order"], 1, 0)
        kpi_grid.addWidget(self.kpi_labels["completed_rate"], 1, 1)
        kpi_grid.addWidget(self.kpi_labels["pending_rate"], 1, 2)
        kpi_grid.addWidget(self.kpi_labels["pending_completed"], 1, 3)

        kpi_layout.addLayout(kpi_grid)
        content_layout.addWidget(kpi_card)

        self.chart_grid = QGridLayout()
        self.chart_grid.setHorizontalSpacing(12)
        self.chart_grid.setVerticalSpacing(12)
        self.chart_grid.setContentsMargins(0, 0, 0, 0)

        self.chart_container = QWidget()
        self.chart_container.setLayout(self.chart_grid)
        content_layout.addWidget(self.chart_container)

        self.chart_items = []
        self.orders_status_card, self.orders_status_canvas, self.orders_status_ax = self.create_chart_card(
            "Orders by Status"
        )
        self.orders_over_time_card, self.orders_over_time_canvas, self.orders_over_time_ax = self.create_chart_card(
            "Orders Over Time"
        )
        self.revenue_over_time_card, self.revenue_over_time_canvas, self.revenue_over_time_ax = self.create_chart_card(
            "Revenue Over Time"
        )
        self.top_products_card, self.top_products_canvas, self.top_products_ax = self.create_chart_card(
            "Top Selling Products"
        )
        self.orders_per_customer_card, self.orders_per_customer_canvas, self.orders_per_customer_ax = (
            self.create_chart_card("Orders per Customer")
        )
        self.delivery_time_card, self.delivery_time_canvas, self.delivery_time_ax = self.create_chart_card(
            "Average Delivery Time"
        )

        self.chart_items.extend(
            [
                (self.orders_status_card, self.orders_status_canvas),
                (self.orders_over_time_card, self.orders_over_time_canvas),
                (self.revenue_over_time_card, self.revenue_over_time_canvas),
                (self.top_products_card, self.top_products_canvas),
                (self.orders_per_customer_card, self.orders_per_customer_canvas),
                (self.delivery_time_card, self.delivery_time_canvas),
            ]
        )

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
        self.on_range_changed()
        self.load_products()
        self.refresh_analytics()
        QTimer.singleShot(0, self._resize_charts)

    def resizeEvent(self, event):
        self.layout_manager.update(self.width())
        self._resize_charts()
        super().resizeEvent(event)

    def _clear_chart_grid(self):
        while self.chart_grid.count():
            item = self.chart_grid.takeAt(0)
            widget = item.widget()
            if widget:
                widget.setParent(None)

    def _apply_desktop_layout(self):
        self.page_card.setMaximumWidth(1600)
        self._arrange_charts(columns=2, min_height=280)
        QTimer.singleShot(0, self._resize_charts)

    def _apply_mobile_layout(self):
        self.page_card.setMaximumWidth(1100)
        self._arrange_charts(columns=1, min_height=240)
        QTimer.singleShot(0, self._resize_charts)

    def _arrange_charts(self, columns, min_height):
        self._clear_chart_grid()
        row = 0
        col = 0
        for card, _canvas in self.chart_items:
            card.setMinimumHeight(min_height)
            self.chart_grid.addWidget(card, row, col)
            col += 1
            if col >= columns:
                col = 0
                row += 1
        rows = row + (1 if col > 0 else 0)
        for idx in range(columns):
            self.chart_grid.setColumnStretch(idx, 1)
        for idx in range(max(rows, 1)):
            self.chart_grid.setRowStretch(idx, 1)

    def create_chart_card(self, title):
        fig = Figure(constrained_layout=True)
        fig.patch.set_facecolor("#151a20")
        ax = fig.add_subplot(111)
        canvas = FigureCanvas(fig)
        canvas.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.style_axis(ax, title)
        card = QFrame()
        card.setObjectName("card")
        card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(12, 12, 12, 12)
        card_layout.setSpacing(6)
        card_layout.addWidget(canvas)
        return card, canvas, ax

    def style_axis(self, ax, title):
        ax.set_facecolor("#151a20")
        ax.set_title(title, color="#e8f0f6", fontsize=11, pad=8)
        ax.tick_params(colors="#e8f0f6", labelsize=9)
        for spine in ax.spines.values():
            spine.set_color("#3c4c5c")
        ax.grid(True, color="#3c4c5c", alpha=0.3)

    def plot_empty(self, ax, message):
        ax.text(0.5, 0.5, message, ha="center", va="center", color="#e8f0f6")
        ax.set_xticks([])
        ax.set_yticks([])

    def load_products(self):
        current_id = self.product_filter.currentData()
        self.product_filter.blockSignals(True)
        self.product_filter.clear()
        self.product_filter.addItem("All Products", None)
        try:
            products = products_repo.fetch_products()
        except Exception as exc:
            self.analytics_status.setText("Error loading products.")
            show_db_error(self, "Could not load products.", exc)
            products = []
        for product_id, name, _price, _notes in products:
            self.product_filter.addItem(f"{name} (ID {product_id})", product_id)
        if current_id is not None:
            idx = self.product_filter.findData(current_id)
            if idx >= 0:
                self.product_filter.setCurrentIndex(idx)
        self.product_filter.blockSignals(False)

    def on_range_changed(self):
        is_custom = self.range_combo.currentText() == "Custom"
        self.start_date_input.setEnabled(is_custom)
        self.end_date_input.setEnabled(is_custom)
        if not is_custom:
            self.start_date_input.clear()
            self.end_date_input.clear()

    def get_filter_dates(self):
        range_text = self.range_combo.currentText()
        today = datetime.today().date()
        if range_text == "All Time":
            return None, None, None
        if range_text == "This Month":
            return today.replace(day=1), today, None
        if range_text == "Last 30 Days":
            return today - timedelta(days=30), today, None
        if range_text == "This Year":
            return today.replace(month=1, day=1), today, None

        start_text = self.start_date_input.text().strip()
        end_text = self.end_date_input.text().strip()
        start_date = parse_date(start_text) if start_text else None
        end_date = parse_date(end_text) if end_text else None
        if start_text and not start_date:
            return None, None, "Start date must be YYYY-MM-DD."
        if end_text and not end_date:
            return None, None, "End date must be YYYY-MM-DD."
        if start_date and end_date and end_date < start_date:
            return None, None, "End date cannot be before start date."
        return start_date, end_date, None

    def refresh_analytics(self):
        self.analytics_status.setText("")
        self.load_products()
        start_date, end_date, error = self.get_filter_dates()
        if error:
            self.analytics_status.setText(error)
            return

        product_id = self.product_filter.currentData()
        start_value = start_date.strftime(DATE_FORMAT) if start_date else None
        end_value = end_date.strftime(DATE_FORMAT) if end_date else None

        try:
            payload = analytics_service.get_analytics_payload(start_value, end_value, product_id)
        except Exception as exc:
            self.analytics_status.setText("Analytics error.")
            show_db_error(self, "Could not load analytics.", exc)
            return

        total_orders = payload["total_orders"]
        total_customers = payload["total_customers"]
        total_products = payload["total_products"]
        total_revenue = payload["total_revenue"]
        avg_order_value = payload["avg_order_value"]
        completed_rate = payload["completed_rate"]
        pending_rate = payload["pending_rate"]
        ratio_text = payload["pending_completed_ratio"]

        self.kpi_labels["orders"].setText(f"Total Orders: {total_orders}")
        self.kpi_labels["customers"].setText(f"Total Customers: {total_customers}")
        self.kpi_labels["products"].setText(f"Total Products: {total_products}")
        self.kpi_labels["revenue"].setText(f"Total Revenue: {format_currency(total_revenue)}")
        self.kpi_labels["avg_order"].setText(
            f"Average Order Value: {format_currency(avg_order_value)}"
        )
        self.kpi_labels["completed_rate"].setText(f"Completed Order Rate: {completed_rate:.1f}%")
        self.kpi_labels["pending_rate"].setText(f"Pending Order Rate: {pending_rate:.1f}%")
        self.kpi_labels["pending_completed"].setText(f"Pending to Completed Ratio: {ratio_text}")

        self.update_orders_by_status_chart(payload["status_counts"])
        self.update_orders_over_time_chart(payload["orders_by_date"])
        self.update_revenue_over_time_chart(payload["revenue_by_date"])
        self.update_top_products_chart(payload["product_counts"])
        self.update_orders_per_customer_chart(payload["customer_counts"])
        self.update_delivery_time_chart(payload["avg_delivery_days"])

    def update_orders_by_status_chart(self, status_counts):
        ax = self.orders_status_ax
        ax.clear()
        self.style_axis(ax, "Orders by Status")
        counts = [status_counts.get(status, 0) for status in self.statuses]
        if sum(counts) == 0:
            self.plot_empty(ax, "No order data")
        else:
            ax.bar(self.statuses, counts, color="#57c8ff")
            ax.tick_params(axis="x", rotation=30)
        self.orders_status_canvas.draw()

    def update_orders_over_time_chart(self, orders_by_date):
        ax = self.orders_over_time_ax
        ax.clear()
        self.style_axis(ax, "Orders Over Time")
        if not orders_by_date:
            self.plot_empty(ax, "No order data")
        else:
            dates = sorted(orders_by_date.keys())
            counts = [orders_by_date[date] for date in dates]
            ax.plot(dates, counts, marker="o", color="#6feaff")
            ax.set_ylabel("Orders", color="#e8f0f6")
            ax.tick_params(axis="x", rotation=45)
        self.orders_over_time_canvas.draw()

    def update_revenue_over_time_chart(self, revenue_by_date):
        ax = self.revenue_over_time_ax
        ax.clear()
        self.style_axis(ax, "Revenue Over Time")
        if not revenue_by_date:
            self.plot_empty(ax, "No revenue data")
        else:
            dates = sorted(revenue_by_date.keys())
            totals = [revenue_by_date[date] for date in dates]
            ax.plot(dates, totals, marker="o", color="#57c8ff")
            ax.set_ylabel("GBP", color="#e8f0f6")
            ax.tick_params(axis="x", rotation=45)
        self.revenue_over_time_canvas.draw()

    def update_top_products_chart(self, product_counts):
        ax = self.top_products_ax
        ax.clear()
        self.style_axis(ax, "Top Selling Products")
        if not product_counts:
            self.plot_empty(ax, "No product data")
        else:
            items = sorted(product_counts.items(), key=lambda item: item[1], reverse=True)[:5]
            labels = [item[0] for item in items]
            counts = [item[1] for item in items]
            ax.barh(labels, counts, color="#6feaff")
            ax.set_xlabel("Orders", color="#e8f0f6")
        self.top_products_canvas.draw()

    def update_orders_per_customer_chart(self, customer_counts):
        ax = self.orders_per_customer_ax
        ax.clear()
        self.style_axis(ax, "Orders per Customer")
        if not customer_counts:
            self.plot_empty(ax, "No customer data")
        else:
            items = sorted(customer_counts.items(), key=lambda item: item[1], reverse=True)[:5]
            labels = [item[0] for item in items]
            counts = [item[1] for item in items]
            ax.barh(labels, counts, color="#57c8ff")
            ax.set_xlabel("Orders", color="#e8f0f6")
        self.orders_per_customer_canvas.draw()

    def update_delivery_time_chart(self, avg_delivery_days):
        ax = self.delivery_time_ax
        ax.clear()
        self.style_axis(ax, "Average Delivery Time")
        if avg_delivery_days is None:
            self.plot_empty(ax, "No delivery data")
        else:
            ax.bar(["Average"], [avg_delivery_days], color="#6feaff")
            ax.set_ylabel("Days", color="#e8f0f6")
        self.delivery_time_canvas.draw()

    def _resize_charts(self):
        for _card, canvas in self.chart_items:
            width = max(canvas.width(), 1)
            height = max(canvas.height(), 1)
            dpi = canvas.figure.get_dpi()
            canvas.figure.set_size_inches(width / dpi, height / dpi, forward=True)
            canvas.draw_idle()
