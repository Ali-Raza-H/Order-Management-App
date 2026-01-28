from datetime import datetime

from app.data.database import connect


def add_order(customer_id, product_id, status="Pending", notes=None, delivery_date=None):
    conn = connect()
    cursor = conn.cursor()
    order_date = datetime.now().strftime("%Y-%m-%d")
    cursor.execute(
        "INSERT INTO orders (customer_id, product_id, status, order_date, delivery_date, notes) VALUES (?, ?, ?, ?, ?, ?)",
        (customer_id, product_id, status, order_date, delivery_date, notes),
    )
    conn.commit()
    conn.close()
    return cursor.lastrowid


def fetch_orders():
    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT
            o.order_id,
            c.first_name || ' ' || c.surname AS customer_name,
            p.name AS product_name,
            o.status,
            o.order_date,
            o.delivery_date,
            o.notes
        FROM orders o
        JOIN customers c ON o.customer_id = c.customer_id
        JOIN products p ON o.product_id = p.product_id
        ORDER BY o.order_date DESC, o.order_id DESC
        """
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def update_order(order_id, status, notes, delivery_date):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE orders SET status = ?, notes = ?, delivery_date = ? WHERE order_id = ?",
        (status, notes, delivery_date, order_id),
    )
    conn.commit()
    updated = cursor.rowcount
    conn.close()
    return updated


def update_order_status(order_id, new_status):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("UPDATE orders SET status = ? WHERE order_id = ?", (new_status, order_id))
    conn.commit()
    updated = cursor.rowcount
    conn.close()
    return updated


def delete_order(order_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM orders WHERE order_id = ?", (order_id,))
    conn.commit()
    deleted = cursor.rowcount
    conn.close()
    return deleted


def count_orders():
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM orders")
    (count,) = cursor.fetchone()
    conn.close()
    return count


def count_orders_by_status():
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT status, COUNT(*) FROM orders GROUP BY status")
    rows = cursor.fetchall()
    conn.close()
    return dict(rows)


def fetch_orders_for_analytics(start_date=None, end_date=None, product_id=None):
    conn = connect()
    cursor = conn.cursor()
    query = """
        SELECT
            o.order_id,
            o.status,
            o.order_date,
            o.delivery_date,
            o.notes,
            p.product_id,
            p.name,
            p.price,
            c.customer_id,
            c.first_name || ' ' || c.surname AS customer_name
        FROM orders o
        JOIN customers c ON o.customer_id = c.customer_id
        JOIN products p ON o.product_id = p.product_id
    """
    conditions = []
    params = []
    if start_date:
        conditions.append("date(o.order_date) >= date(?)")
        params.append(start_date)
    if end_date:
        conditions.append("date(o.order_date) <= date(?)")
        params.append(end_date)
    if product_id:
        conditions.append("o.product_id = ?")
        params.append(product_id)
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    query += " ORDER BY o.order_date ASC, o.order_id ASC"
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return rows
