import re
from datetime import datetime

from .constants import DATE_FORMAT

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def is_valid_email(email):
    return bool(EMAIL_RE.match(email))


def is_valid_phone(phone):
    digits = re.sub(r"\D", "", phone)
    return 7 <= len(digits) <= 15


def parse_date(value):
    if not value:
        return None
    try:
        return datetime.strptime(value, DATE_FORMAT).date()
    except ValueError:
        return None
