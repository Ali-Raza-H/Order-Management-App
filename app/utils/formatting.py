
def format_currency(value):
    try:
        return f"GBP {float(value):,.2f}"
    except (TypeError, ValueError):
        return "GBP 0.00"
