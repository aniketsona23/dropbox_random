def validate_resource_name(value: str) -> str:
    value = value.strip()

    if not value:
        raise ValueError("Name cannot be empty")

    if len(value) > 255:
        raise ValueError("Name length should be less than 256 characters")

    if value in (".", ".."):
        raise ValueError("Invalid Name")

    if any(char in value for char in ("/", "\\", "\x00")):
        raise ValueError("Name contains invalid characters")

    return value
