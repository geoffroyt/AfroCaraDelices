import re
from typing import Optional

def validate_phone_number(phone: str) -> bool:
    """Validate phone number format (French format)"""
    # Basic validation for French phone numbers
    pattern = r'^(\+33|0)[1-9](\d{2}){4}$'
    return bool(re.match(pattern, phone.replace(" ", "")))

def validate_email(email: str) -> bool:
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))
