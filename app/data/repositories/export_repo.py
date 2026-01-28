from app.data.database import connect


def fetch_orders_export():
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


def fetch_customers_export():
    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT customer_id, first_name, surname, email, phone, address
        FROM customers
        ORDER BY customer_id ASC
        """
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def fetch_products_export():
    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT product_id, name, price, notes
        FROM products
        ORDER BY product_id ASC
        """
    )
    rows = cursor.fetchall()
    conn.close()
    return rows
