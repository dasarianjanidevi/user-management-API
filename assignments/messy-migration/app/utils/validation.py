import re
from typing import Optional, Dict, Any
from app.utils.errors import ValidationError

def validate_email(email: str) -> bool:
    """Validate email format."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

def validate_user_input(data: Dict[str, Any], required_fields: Optional[list] = None) -> None:
    """Validate user input data."""
    if not data or not isinstance(data, dict):
        raise ValidationError("Invalid request data")

    if required_fields:
        missing_fields = [field for field in required_fields if field not in data]
        if missing_fields:
            raise ValidationError(f"Missing required fields: {', '.join(missing_fields)}")

    if 'email' in data and not validate_email(data['email']):
        raise ValidationError("Invalid email format")
