def validate(input_text: str) -> tuple[bool, str]:
    text = input_text
    if text.endswith("\n"):
        text = text[:-1]
        if text.endswith("\r"):
            text = text[:-1]

    parts = text.split()
    if len(parts) != 4 or any(not part.isascii() or not part.isdigit() for part in parts):
        return False, "format: expected four ASCII integers on one line"

    for part in parts:
        value = part.lstrip("0") or "0"
        if value == "0" or len(value) > 10 or (len(value) == 10 and value > "1000000000"):
            return False, "range: each integer must be between 1 and 10^9"

    return True, ""
