from app.data.database import connect


def _normalize_price(value):
    if isinstance(value, (int, float)):
        return float(value)
    cleaned = (
        str(value)
        .replace(",", "")
        .replace("\u00a3", "")
        .replace("$", "")
        .strip()
    )
    return float(cleaned)


def add_product(name, price, notes=None):
    conn = connect()
    cursor = conn.cursor()

    price_value = _normalize_price(price)
    cursor.execute(
        "INSERT INTO products (name, price, notes) VALUES (?, ?, ?)",
        (name, price_value, notes),
    )
    new_id = cursor.lastrowid

    conn.commit()
    conn.close()
    return new_id


def delete_product(product_id):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("SELECT 1 FROM orders WHERE product_id = ? LIMIT 1", (product_id,))
    if cursor.fetchone():
        conn.close()
        raise ValueError("Cannot delete a product that has existing orders.")

    cursor.execute("DELETE FROM products WHERE product_id = ?", (product_id,))
    deleted = cursor.rowcount

    conn.commit()
    conn.close()
    return deleted


def fetch_products():
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT product_id, name, price, notes FROM products")
    fetched_products = cursor.fetchall()
    conn.close()
    return fetched_products


def update_product(product_id, name, price, notes=None):
    conn = connect()
    cursor = conn.cursor()

    price_value = _normalize_price(price)
    cursor.execute(
        "UPDATE products SET name = ?, price = ?, notes = ? WHERE product_id = ?",
        (name, price_value, notes, product_id),
    )
    conn.commit()
    updated = cursor.rowcount
    conn.close()
    return updated


def count_products():
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM products")
    (count,) = cursor.fetchone()
    conn.close()
    return count
