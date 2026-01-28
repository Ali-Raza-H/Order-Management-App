from app.data.repositories import customers_repo, orders_repo, products_repo
from app.utils.constants import ORDER_STATUSES, REVENUE_STATUSES
from app.utils.validators import parse_date


def get_analytics_payload(start_date=None, end_date=None, product_id=None):
    orders = orders_repo.fetch_orders_for_analytics(start_date, end_date, product_id)

    total_orders = len(orders)
    total_customers = customers_repo.count_customers()
    total_products = products_repo.count_products()
    total_revenue = 0.0
    revenue_orders = 0
    status_counts = {status: 0 for status in ORDER_STATUSES}
    orders_by_date = {}
    revenue_by_date = {}
    product_counts = {}
    customer_counts = {}
    delivery_days = []

    for row in orders:
        (
            _order_id,
            status,
            order_date,
            delivery_date,
            _notes,
            _product_id,
            product_name,
            product_price,
            _customer_id,
            customer_name,
        ) = row

        status_counts[status] = status_counts.get(status, 0) + 1
        orders_by_date[order_date] = orders_by_date.get(order_date, 0) + 1
        product_counts[product_name] = product_counts.get(product_name, 0) + 1
        customer_counts[customer_name] = customer_counts.get(customer_name, 0) + 1

        price_value = float(product_price or 0.0)
        if status in REVENUE_STATUSES:
            total_revenue += price_value
            revenue_orders += 1
            revenue_by_date[order_date] = revenue_by_date.get(order_date, 0.0) + price_value

        if delivery_date:
            order_date_value = parse_date(order_date)
            delivery_date_value = parse_date(delivery_date)
            if order_date_value and delivery_date_value:
                delivery_days.append((delivery_date_value - order_date_value).days)

    completed_count = status_counts.get("Completed", 0) + status_counts.get("Shipped", 0)
    pending_count = status_counts.get("Pending", 0)
    completed_rate = (completed_count / total_orders * 100) if total_orders else 0.0
    pending_rate = (pending_count / total_orders * 100) if total_orders else 0.0
    avg_order_value = (total_revenue / revenue_orders) if revenue_orders else 0.0
    avg_delivery_days = (sum(delivery_days) / len(delivery_days)) if delivery_days else None

    ratio_text = f"{pending_count} : {completed_count}" if completed_count else "N/A"

    return {
        "total_orders": total_orders,
        "total_customers": total_customers,
        "total_products": total_products,
        "total_revenue": total_revenue,
        "avg_order_value": avg_order_value,
        "completed_rate": completed_rate,
        "pending_rate": pending_rate,
        "pending_completed_ratio": ratio_text,
        "status_counts": status_counts,
        "orders_by_date": orders_by_date,
        "revenue_by_date": revenue_by_date,
        "product_counts": product_counts,
        "customer_counts": customer_counts,
        "avg_delivery_days": avg_delivery_days,
    }
