"""Input validation helpers."""


class ValidationError(ValueError):
    """Raised when a request contains invalid data."""


def validate_message(text, max_chars: int = 8000) -> str:
    if not isinstance(text, str) or not text.strip():
        raise ValidationError("Type a question before sending.")
    text = text.strip()
    if len(text) > max_chars:
        raise ValidationError(f"That message is too long. Keep it under {max_chars} characters.")
    return text


def validate_id(value, label: str = "id") -> int:
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise ValidationError(f"Invalid {label}.")
    if number <= 0:
        raise ValidationError(f"Invalid {label}.")
    return number
