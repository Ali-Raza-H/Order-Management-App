from app.data.repositories import stock_repo


def list_stock():
    rows = stock_repo.list_stock()
    return [
        {
            "product_id": pid,
            "name": name,
            "price": price,
            "notes": notes,
            "stock_on_hand": stock,
            "reorder_point": reorder_point,
            "reorder_qty": reorder_qty,
            "is_low": stock <= reorder_point,
        }
        for (pid, name, price, notes, stock, reorder_point, reorder_qty) in rows
    ]


def low_stock():
    rows = stock_repo.low_stock()
    return [
        {
            "product_id": pid,
            "name": name,
            "stock_on_hand": stock,
            "reorder_point": reorder_point,
            "reorder_qty": reorder_qty,
        }
        for (pid, name, stock, reorder_point, reorder_qty) in rows
    ]


def _validate_amount(amount):
    try:
        value = int(amount)
    except (TypeError, ValueError):
        raise ValueError("Amount must be an integer.")
    if value <= 0:
        raise ValueError("Amount must be greater than zero.")
    return value


def restock(product_id, amount, note=None):
    value = _validate_amount(amount)
    return stock_repo.adjust_stock(product_id, value, "restock", note)


def consume(product_id, amount, reason="consume", note=None, allow_negative=False):
    value = _validate_amount(amount)
    return stock_repo.adjust_stock(product_id, -value, reason, note, allow_negative=allow_negative)


def update_thresholds(product_id, reorder_point, reorder_qty):
    rp = int(reorder_point) if reorder_point is not None else 0
    rq = int(reorder_qty) if reorder_qty is not None else 0
    if rp < 0 or rq < 0:
        raise ValueError("Thresholds cannot be negative.")
    stock_repo.set_thresholds(product_id, rp, rq)
    return rp, rq


def get_transactions(product_id=None, limit=100):
    return stock_repo.fetch_transactions(product_id, limit)


def available_stock(product_id):
    return stock_repo.available_stock(product_id)
