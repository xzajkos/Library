from datetime import datetime
from typing import Optional


def parse_date(date_str: str) -> Optional[datetime]:
    try:
        return datetime.fromisoformat(date_str)
    except:
        return None


def format_date(date_str: str) -> str:
    dt = parse_date(date_str)
    if dt:
        return dt.strftime("%Y-%m-%d %H:%M")
    return date_str


def validate_email(email: str) -> bool:
    return '@' in email and '.' in email.split('@')[1]


def validate_isbn(isbn: str) -> bool:
    cleaned = isbn.replace('-', '').replace(' ', '')
    return cleaned.isdigit() and len(cleaned) in [10, 13]

