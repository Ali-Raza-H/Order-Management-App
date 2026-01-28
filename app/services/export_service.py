import csv
import json
from datetime import datetime
from pathlib import Path

from app.config import STORAGE_DIR
from app.data.repositories import export_repo
from app.services import analytics_service


def _timestamp():
    return datetime.now().strftime("%Y-%m-%d_%H-%M")


def default_export_path(prefix, ext="csv"):
    exports_dir = STORAGE_DIR / "exports"
    filename = f"{prefix}_{_timestamp()}.{ext}"
    return exports_dir / filename


def _normalize_export_path(path, ext):
    if not path:
        file_path = default_export_path("export", ext)
    else:
        file_path = Path(path)
    if file_path.is_dir():
        file_path = file_path / f"export_{_timestamp()}.{ext}"
    if file_path.suffix.lower() != f".{ext}":
        file_path = file_path.with_suffix(f".{ext}")
    file_path.parent.mkdir(parents=True, exist_ok=True)
    return file_path


def _write_csv(path, headers, rows):
    file_path = _normalize_export_path(path, "csv")
    with file_path.open("w", newline="", encoding="utf-8-sig") as file_obj:
        writer = csv.writer(file_obj)
        writer.writerow(headers)
        cleaned_rows = [
            ["" if value is None else value for value in row] for row in rows
        ]
        writer.writerows(cleaned_rows)
    return file_path


def export_orders(path=None):
    headers = [
        "order_id",
        "customer_name",
        "product_name",
        "status",
        "order_date",
        "delivery_date",
        "notes",
    ]
    rows = export_repo.fetch_orders_export()
    export_path = path or default_export_path("orders", "csv")
    return _write_csv(export_path, headers, rows)


def export_customers(path=None):
    headers = ["customer_id", "first_name", "surname", "email", "phone", "address"]
    rows = export_repo.fetch_customers_export()
    export_path = path or default_export_path("customers", "csv")
    return _write_csv(export_path, headers, rows)


def export_products(path=None):
    headers = ["product_id", "name", "price", "notes"]
    rows = export_repo.fetch_products_export()
    export_path = path or default_export_path("products", "csv")
    return _write_csv(export_path, headers, rows)


def export_analytics(csv_path=None, json_path=None):
    payload = analytics_service.get_analytics_payload()

    summary_rows = [
        ("summary", "total_orders", payload.get("total_orders", 0)),
        ("summary", "total_customers", payload.get("total_customers", 0)),
        ("summary", "total_products", payload.get("total_products", 0)),
        ("summary", "total_revenue", payload.get("total_revenue", 0.0)),
        ("summary", "avg_order_value", payload.get("avg_order_value", 0.0)),
    ]

    status_counts = payload.get("status_counts", {})
    status_rows = [
        ("orders_by_status", status, count)
        for status, count in status_counts.items()
    ]

    product_counts = payload.get("product_counts", {})
    top_products = sorted(
        product_counts.items(), key=lambda item: item[1], reverse=True
    )
    product_rows = [
        ("top_products", name, count) for name, count in top_products
    ]

    csv_rows = summary_rows + status_rows + product_rows
    export_csv_path = csv_path or default_export_path("analytics", "csv")
    csv_file = _write_csv(export_csv_path, ["section", "metric", "value"], csv_rows)

    if json_path is not None:
        json_file = _normalize_export_path(json_path, "json")
    else:
        csv_base = _normalize_export_path(export_csv_path, "csv")
        json_candidate = csv_base.with_name(f"{csv_base.stem}_summary.json")
        json_file = _normalize_export_path(json_candidate, "json")

    json_payload = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "total_orders": payload.get("total_orders", 0),
        "total_customers": payload.get("total_customers", 0),
        "total_revenue": payload.get("total_revenue", 0.0),
        "orders_by_status": status_counts,
        "top_products": top_products,
    }
    with json_file.open("w", encoding="utf-8") as file_obj:
        json.dump(json_payload, file_obj, indent=2)

    return csv_file, json_file
