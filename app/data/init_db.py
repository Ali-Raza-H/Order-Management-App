from datetime import datetime

from app.config import STORAGE_DIR
from app.data.database import connect
from app.utils.constants import DATE_FORMAT

DEFAULT_PRODUCTS = [
    ("Obsidian OverDrive", 788.90),
    ("Polar Power", 938.40),
    ("BlackOut Beast", 1283.40),
    ("Arctic Apex", 1519.15),
    ("Polar Prism", 1708.90),
    ("Shadow Sentinel", 2139.00),
]

_DB_INITIALIZED = False

CUSTOMERS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS {table} (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    surname TEXT NOT NULL,
    email TEXT NOT NULL,
    phone TEXT NOT NULL,
    address TEXT NOT NULL
)
"""

PRODUCTS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS {table} (
    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    price REAL NOT NULL,
    notes TEXT
)
"""

ORDERS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS {table} (
    order_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    status TEXT NOT NULL,
    order_date TEXT NOT NULL,
    delivery_date TEXT,
    notes TEXT,
    FOREIGN KEY(customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY(product_id) REFERENCES products(product_id)
)
"""

USERS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS {table} (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL
)
"""

STOCK_TRANSACTIONS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS {table} (
    transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL,
    delta INTEGER NOT NULL,
    reason TEXT NOT NULL,
    note TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY(product_id) REFERENCES products(product_id)
)
"""


def _ensure_storage_dir():
    STORAGE_DIR.mkdir(parents=True, exist_ok=True)


def _get_connection(conn):
    if conn is None:
        return connect(), True
    return conn, False


def _normalize_price(value):
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    cleaned = (
        str(value)
        .replace(",", "")
        .replace("\u00a3", "")
        .replace("$", "")
        .strip()
    )
    return float(cleaned) if cleaned else None


def _first_value(row, *keys):
    for key in keys:
        if key in row:
            value = row[key]
            if value is not None and value != "":
                return value
    return None


def _table_columns(conn, table):
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info({table})")
    return {row[1] for row in cursor.fetchall()}


def _fetch_rows(conn, table):
    cursor = conn.cursor()
    cursor.execute(f"SELECT * FROM {table}")
    columns = [col[0] for col in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def _get_id_set(conn, table, column):
    cursor = conn.cursor()
    cursor.execute(f"SELECT {column} FROM {table}")
    return {row[0] for row in cursor.fetchall() if row[0] is not None}


def _add_column_if_missing(conn, table, column_name, column_def):
    columns = _table_columns(conn, table)
    if column_name not in columns:
        cursor = conn.cursor()
        cursor.execute(f"ALTER TABLE {table} ADD COLUMN {column_def}")
        conn.commit()


def _ensure_stock_support(conn):
    # Ensure product stock columns exist
    _add_column_if_missing(conn, "products", "stock_on_hand", "stock_on_hand INTEGER NOT NULL DEFAULT 0")
    _add_column_if_missing(conn, "products", "reorder_point", "reorder_point INTEGER NOT NULL DEFAULT 0")
    _add_column_if_missing(conn, "products", "reorder_qty", "reorder_qty INTEGER NOT NULL DEFAULT 0")

    # Ensure stock transactions table exists
    cursor = conn.cursor()
    cursor.execute(STOCK_TRANSACTIONS_TABLE_SQL.format(table="stock_transactions"))
    conn.commit()


def _needs_migration(columns, required):
    return not required.issubset(columns)


def _migrate_customers(conn):
    columns = _table_columns(conn, "customers")
    required = {"customer_id", "first_name", "surname", "email", "phone", "address"}
    if not columns or not _needs_migration(columns, required):
        return

    rows = _fetch_rows(conn, "customers")
    cursor = conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS customers_new")
    cursor.execute(CUSTOMERS_TABLE_SQL.format(table="customers_new"))

    for row in rows:
        customer_id = _first_value(row, "customer_id", "CustomerID", "customerID")
        name = _first_value(row, "name") or ""
        first_name = _first_value(row, "first_name", "firstName") or ""
        surname = _first_value(row, "surname", "sureName") or ""

        if not first_name or not surname:
            parts = name.strip().split()
            if not first_name:
                first_name = parts[0] if parts else ""
            if not surname:
                surname = " ".join(parts[1:]) if len(parts) > 1 else ""

        email = _first_value(row, "email", "emailAddress") or ""
        phone = _first_value(row, "phone", "phoneNumber") or ""
        address = _first_value(row, "address", "customerAddress") or ""

        cursor.execute(
            """
            INSERT INTO customers_new (customer_id, first_name, surname, email, phone, address)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (customer_id, first_name, surname, email, phone, address),
        )

    cursor.execute("DROP TABLE customers")
    cursor.execute("ALTER TABLE customers_new RENAME TO customers")


def _migrate_products(conn):
    columns = _table_columns(conn, "products")
    required = {"product_id", "name", "price", "notes"}
    if not columns or not _needs_migration(columns, required):
        return

    rows = _fetch_rows(conn, "products")
    cursor = conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS products_new")
    cursor.execute(PRODUCTS_TABLE_SQL.format(table="products_new"))

    for row in rows:
        product_id = _first_value(row, "product_id", "productID", "PCID")
        name = _first_value(row, "name", "PCName") or ""
        price_raw = _first_value(row, "price", "PCPrice")
        price = _normalize_price(price_raw) if price_raw is not None else 0.0
        notes = _first_value(row, "notes", "Notes")

        cursor.execute(
            """
            INSERT INTO products_new (product_id, name, price, notes)
            VALUES (?, ?, ?, ?)
            """,
            (product_id, name, price, notes),
        )

    cursor.execute("DROP TABLE products")
    cursor.execute("ALTER TABLE products_new RENAME TO products")


def _migrate_orders(conn, customer_ids, product_ids):
    columns = _table_columns(conn, "orders")
    required = {
        "order_id",
        "customer_id",
        "product_id",
        "status",
        "order_date",
        "delivery_date",
        "notes",
    }
    if not columns or not _needs_migration(columns, required):
        return

    rows = _fetch_rows(conn, "orders")
    cursor = conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS orders_new")
    cursor.execute(ORDERS_TABLE_SQL.format(table="orders_new"))

    for row in rows:
        order_id = _first_value(row, "order_id", "orderID")
        customer_id = _first_value(row, "customer_id", "customerID", "CustomerID")
        product_id = _first_value(row, "product_id", "productID", "PCID")
        if customer_ids and customer_id not in customer_ids:
            continue
        if product_ids and product_id not in product_ids:
            continue

        status = _first_value(row, "status") or "Pending"
        order_date = _first_value(row, "order_date", "orderDate")
        if not order_date:
            order_date = datetime.now().strftime(DATE_FORMAT)
        delivery_date = _first_value(row, "delivery_date", "deliveryDate")
        notes = _first_value(row, "notes")

        cursor.execute(
            """
            INSERT INTO orders_new (
                order_id,
                customer_id,
                product_id,
                status,
                order_date,
                delivery_date,
                notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (order_id, customer_id, product_id, status, order_date, delivery_date, notes),
        )

    cursor.execute("DROP TABLE orders")
    cursor.execute("ALTER TABLE orders_new RENAME TO orders")


def _migrate_users(conn):
    columns = _table_columns(conn, "users")
    required = {"user_id", "username", "password_hash", "role"}
    if not columns or not _needs_migration(columns, required):
        return

    rows = _fetch_rows(conn, "users")
    cursor = conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS users_new")
    cursor.execute(USERS_TABLE_SQL.format(table="users_new"))

    for row in rows:
        user_id = _first_value(row, "user_id", "userID")
        username = _first_value(row, "username") or ""
        password_hash = _first_value(row, "password_hash", "passwordHash") or ""
        role = _first_value(row, "role") or "staff"

        cursor.execute(
            """
            INSERT INTO users_new (user_id, username, password_hash, role)
            VALUES (?, ?, ?, ?)
            """,
            (user_id, username, password_hash, role),
        )

    cursor.execute("DROP TABLE users")
    cursor.execute("ALTER TABLE users_new RENAME TO users")


def migrate_schema(conn):
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = OFF")
    try:
        _migrate_customers(conn)
        _migrate_products(conn)
        _ensure_stock_support(conn)
        customer_ids = _get_id_set(conn, "customers", "customer_id")
        product_ids = _get_id_set(conn, "products", "product_id")
        _migrate_orders(conn, customer_ids, product_ids)
        _migrate_users(conn)
    finally:
        cursor.execute("PRAGMA foreign_keys = ON")
    conn.commit()


def create_database(conn=None):
    _ensure_storage_dir()
    conn, should_close = _get_connection(conn)
    cursor = conn.cursor()

    cursor.execute(CUSTOMERS_TABLE_SQL.format(table="customers"))
    cursor.execute(PRODUCTS_TABLE_SQL.format(table="products"))
    _ensure_stock_support(conn)
    cursor.execute(ORDERS_TABLE_SQL.format(table="orders"))
    cursor.execute(USERS_TABLE_SQL.format(table="users"))

    conn.commit()
    migrate_schema(conn)

    if should_close:
        conn.close()


def insert_default_products(conn=None):
    _ensure_storage_dir()
    conn, should_close = _get_connection(conn)
    if should_close:
        create_database(conn)
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM products")
    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            "INSERT INTO products (name, price) VALUES (?, ?)",
            DEFAULT_PRODUCTS,
        )
        # Seed sensible starter stock and thresholds for defaults
        cursor.execute(
            "UPDATE products SET stock_on_hand = 10, reorder_point = 2, reorder_qty = 5"
        )

    conn.commit()
    if should_close:
        conn.close()


def clear_database():
    _ensure_storage_dir()
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("DROP TABLE IF EXISTS stock_transactions")
    cursor.execute("DROP TABLE IF EXISTS orders")
    cursor.execute("DROP TABLE IF EXISTS products")
    cursor.execute("DROP TABLE IF EXISTS customers")

    conn.commit()
    conn.close()


def ensure_db_initialized():
    global _DB_INITIALIZED
    if _DB_INITIALIZED:
        return

    _ensure_storage_dir()
    conn = connect()
    try:
        create_database(conn)
        insert_default_products(conn)
    finally:
        conn.close()

    from app.services import auth_service

    auth_service.ensure_default_admin()
    _DB_INITIALIZED = True


def init_database():
    ensure_db_initialized()
