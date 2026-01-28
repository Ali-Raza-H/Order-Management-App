from app.data.database import connect


def _fetch_product_row(conn, product_id):
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT product_id, name, stock_on_hand, reorder_point, reorder_qty
        FROM products WHERE product_id = ?
        """,
        (product_id,),
    )
    row = cursor.fetchone()
    if not row:
        raise ValueError("Product not found.")
    return row


def list_stock():
    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT
            product_id,
            name,
            price,
            notes,
            stock_on_hand,
            reorder_point,
            reorder_qty
        FROM products
        ORDER BY name ASC
        """
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def low_stock():
    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT
            product_id,
            name,
            stock_on_hand,
            reorder_point,
            reorder_qty
        FROM products
        WHERE stock_on_hand <= reorder_point
        ORDER BY stock_on_hand ASC, name ASC
        """
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def adjust_stock(product_id, delta, reason, note=None, allow_negative=False):
    conn = connect()
    cursor = conn.cursor()

    pid, name, current_stock, reorder_point, reorder_qty = _fetch_product_row(conn, product_id)
    new_stock = current_stock + delta
    if new_stock < 0 and not allow_negative:
        conn.close()
        raise ValueError(f"Insufficient stock for {name} (have {current_stock}, need {abs(delta)}).")

    cursor.execute(
        "UPDATE products SET stock_on_hand = ? WHERE product_id = ?",
        (new_stock, product_id),
    )
    cursor.execute(
        """
        INSERT INTO stock_transactions (product_id, delta, reason, note)
        VALUES (?, ?, ?, ?)
        """,
        (product_id, delta, reason, note),
    )
    conn.commit()
    conn.close()
    return new_stock


def set_thresholds(product_id, reorder_point, reorder_qty):
    conn = connect()
    cursor = conn.cursor()
    _fetch_product_row(conn, product_id)  # ensure exists
    cursor.execute(
        """
        UPDATE products
        SET reorder_point = ?, reorder_qty = ?
        WHERE product_id = ?
        """,
        (reorder_point, reorder_qty, product_id),
    )
    conn.commit()
    conn.close()


def fetch_transactions(product_id=None, limit=100):
    conn = connect()
    cursor = conn.cursor()
    query = """
        SELECT
            t.transaction_id,
            t.product_id,
            p.name,
            t.delta,
            t.reason,
            t.note,
            t.created_at
        FROM stock_transactions t
        JOIN products p ON p.product_id = t.product_id
    """
    params = []
    if product_id:
        query += " WHERE t.product_id = ?"
        params.append(product_id)
    query += " ORDER BY t.created_at DESC, t.transaction_id DESC LIMIT ?"
    params.append(limit)
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return rows


def available_stock(product_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT stock_on_hand FROM products WHERE product_id = ?", (product_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        raise ValueError("Product not found.")
    return row[0]
