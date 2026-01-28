from app.data.database import connect


def add_customer(first_name, surname, email, phone, address):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO customers (first_name, surname, email, phone, address) VALUES (?, ?, ?, ?, ?)",
        (first_name, surname, email, phone, address),
    )
    conn.commit()
    conn.close()
    return cursor.lastrowid


def fetch_customers():
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT customer_id, first_name, surname FROM customers")
    rows = cursor.fetchall()
    conn.close()
    return rows


def fetch_customers_full():
    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT customer_id, first_name, surname, email, phone, address FROM customers"
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def update_customer(customer_id, first, sure, email, phone, address):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE customers SET first_name = ?, surname = ?, email = ?, phone = ?, address = ? WHERE customer_id = ?",
        (first, sure, email, phone, address, customer_id),
    )
    conn.commit()
    updated = cursor.rowcount
    conn.close()
    return updated


def count_customers():
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM customers")
    (count,) = cursor.fetchone()
    conn.close()
    return count
